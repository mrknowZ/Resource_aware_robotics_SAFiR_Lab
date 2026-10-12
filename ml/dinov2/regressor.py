"""Frozen-DINOv2 feature regression: train/evaluate CLI mirroring
ml/traversability/baseline.py's interface (train/evaluate subcommands, training-only
normalization, checkpoint saving, --allow-fixture guard), consuming the same
dataset.json manifest produced by ml/aerial_features/pipeline.py.

The backbone (DINOv2 ViT-S/14) is always frozen: its parameters carry
requires_grad=False and every forward pass through it runs under torch.no_grad in
ml/dinov2/features.py. Only the small MLP regression head is trained.
"""
import argparse
import json
import random
import resource
import subprocess
import time
from pathlib import Path

import numpy as np
import torch
import torchvision
from PIL import Image
from torch import nn
from torch.utils.data import DataLoader, Dataset

from ml.aerial_features.pipeline import validate_splits
from ml.data_readiness.audit import sha256
from ml.dinov2.features import (DEFAULT_REPO_PATH, DEFAULT_WEIGHTS_PATH, FEATURE_DIM,
                                LICENSE, REPO_COMMIT, REPO_SOURCE, VARIANT, WEIGHTS_SHA256,
                                WEIGHTS_URL, grid_size, load_backbone, pooled_features, preprocess)

# Same manifest contract as the ResNet18 baseline: identical patches, labels and
# splits are required for a fair comparison (D-015).
from ml.traversability.baseline import errors, load_manifest, normalization, predictions

DEFAULT_PIXELS = 224  # 16x16 = 256 patch tokens; a multiple of the 14px DINOv2 stride.


class Patches(Dataset):
    """Same integrity checks as ml.traversability.baseline.Patches (patch path must
    stay under the manifest directory; patch bytes must match the recorded hash), but
    with DINOv2's own preprocessing (resize to a multiple of 14, ImageNet
    normalization) instead of the ResNet18 baseline's per-image min-max scaling.
    """
    def __init__(self, manifest_path, rows, metric, norm, pixels):
        grid_size(pixels)  # fail fast on an invalid patch-grid size
        self.base = Path(manifest_path).resolve().parent
        self.rows, self.metric, self.norm, self.pixels = rows, metric, norm, pixels

    def __len__(self): return len(self.rows)

    def __getitem__(self, i):
        row = self.rows[i]; path = (self.base/row['image']).resolve()
        if self.base not in path.parents or sha256(path) != row['patch_sha256']:
            raise ValueError('patch path or hash mismatch')
        with Image.open(path) as im:
            a = np.asarray(im.convert('RGB').resize((self.pixels, self.pixels), Image.BILINEAR), dtype=np.uint8)
        x = preprocess(a, self.pixels)
        raw = float(row[self.metric])
        if not np.isfinite(raw): raise ValueError('nonfinite target')
        label = (raw-self.norm['min'])/(self.norm['max']-self.norm['min'])
        return x, torch.tensor([label], dtype=torch.float32)


class DinoV2Regressor(nn.Module):
    """Frozen DINOv2 backbone + mean-pooled features + small trainable MLP head.

    Head shape [FEATURE_DIM,256,64,1] matches the ResNet18 baseline's head *depth and
    hidden widths* ([512,256,64,1]); the input width follows the backbone's native
    feature dimension (384 for ViT-S/14) rather than padding or truncating to 512,
    since altering the frozen feature width would not be a meaningful way to match
    trainable budget. What is matched is architecture depth, hidden layer sizes,
    activation, and output squashing -- only the frozen backbones differ.
    """
    def __init__(self, backbone):
        super().__init__()
        self.backbone = backbone
        for parameter in self.backbone.parameters():
            parameter.requires_grad_(False)
        self.head = nn.Sequential(nn.Linear(FEATURE_DIM, 256), nn.ReLU(), nn.Linear(256, 64),
                                  nn.ReLU(), nn.Linear(64, 1), nn.Sigmoid())

    def forward(self, x):
        features = pooled_features(self.backbone, x)
        return self.head(features)


def build_backbone_metadata(backbone, weights_path):
    """Record whether the real pinned DINOv2 checkpoint or an injected (test-only,
    non-pretrained) backbone stand-in produced this model, so a checkpoint can never
    be mistaken for a real result once inspected."""
    if backbone is None:
        return {'backbone_stubbed': False, 'weights_path': str(weights_path),
                'weights_sha256_actual': sha256(weights_path)}
    return {'backbone_stubbed': True, 'weights_path': None, 'weights_sha256_actual': None}


def build_model(repo_path=DEFAULT_REPO_PATH, weights_path=DEFAULT_WEIGHTS_PATH, backbone=None):
    """backbone: injection point for tests (a stand-in module implementing
    forward_features(x) -> {'x_norm_patchtokens': tensor}). When None (the default,
    and the only path used for a real research result), the pinned checkpoint is
    loaded from repo_path/weights_path via ml.dinov2.features.load_backbone.
    """
    net = backbone if backbone is not None else load_backbone(repo_path, weights_path)
    return DinoV2Regressor(net)


def train(dataset, output, metric='Mz', epochs=5, batch_size=16, lr=5e-5, seed=42,
          device='cpu', pixels=DEFAULT_PIXELS, repo_path=DEFAULT_REPO_PATH,
          weights_path=DEFAULT_WEIGHTS_PATH, allow_fixture=False, backbone=None):
    if epochs < 1 or batch_size < 2 or not np.isfinite(lr) or lr <= 0:
        raise ValueError('invalid training budget')
    grid_size(pixels)
    data = load_manifest(dataset, allow_fixture)
    from ml.data_readiness.boundaries import validate_samples
    validate_samples(data['samples'], metric=metric)
    rows = data['samples']; norm = normalization(rows, metric)
    tr = [r for r in rows if r['split']=='train']; va = [r for r in rows if r['split']=='val']
    if len(tr) < 2: raise ValueError('need at least two training samples')
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)
    torch.use_deterministic_algorithms(True)
    torch.backends.cudnn.benchmark = False
    output = Path(output); output.mkdir(parents=True, exist_ok=False)
    backbone_meta = build_backbone_metadata(backbone, weights_path)
    config = {'metric': metric, 'epochs': epochs, 'batch_size': batch_size, 'lr': lr,
              'seed': seed, 'device': device, 'pixels': pixels, 'patch_grid': grid_size(pixels),
              'optimizer': 'Adam', 'loss': 'MSE on train-normalized labels',
              'backbone': VARIANT, 'backbone_frozen': True, 'feature_dim': FEATURE_DIM,
              'pooling': 'mean over DINOv2 x_norm_patchtokens (global average pooling)',
              'head': [FEATURE_DIM, 256, 64, 1], 'output': 'sigmoid',
              'preprocessing': 'RGB resize bilinear to a multiple of 14; ImageNet mean/std normalization',
              'repo_source': REPO_SOURCE, 'repo_commit': REPO_COMMIT,
              'weights_url': WEIGHTS_URL, 'weights_sha256_expected': WEIGHTS_SHA256,
              'license': LICENSE, **backbone_meta,
              'dataset_sha256': sha256(dataset), 'domain': data['domain'],
              'torch': str(torch.__version__), 'torchvision': str(torchvision.__version__),
              'numpy': str(np.__version__),
              'git_commit': subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
              'git_dirty': bool(subprocess.check_output(['git','status','--porcelain'],text=True)),
              'normalization': norm, 'test_used_for_selection': False,
              'label_units': data['units'][metric], 'single_seed_preliminary': True}
    from ml.data_readiness.model_provenance import model_record
    config['model_provenance'] = model_record('dinov2', checkpoint=weights_path,
        preprocessing=config.get('preprocessing', 'RGB resize bilinear; ImageNet mean/std'), pixels=pixels,
        checkpoint_sha256=config.get('weights_sha256_actual'), resolved_revision=config.get('repo_commit'))
    (output/'config.json').write_text(json.dumps(config, indent=2)+'\n')
    generator = torch.Generator().manual_seed(seed)
    training = DataLoader(Patches(dataset,tr,metric,norm,pixels), batch_size=batch_size,
                          shuffle=True, generator=generator, num_workers=0)
    validation = DataLoader(Patches(dataset,va,metric,norm,pixels), batch_size=batch_size, num_workers=0)
    net = build_model(repo_path, weights_path, backbone).to(device)
    optimizer = torch.optim.Adam((p for p in net.parameters() if p.requires_grad), lr=lr)
    if device.startswith('cuda'): torch.cuda.reset_peak_memory_stats()
    started = time.monotonic(); cpu_start = time.process_time(); history=[]; best=float('inf')
    for epoch in range(epochs):
        net.train(); total=0.; count=0
        for x,y in training:
            optimizer.zero_grad(); pred=net(x.to(device))
            loss=nn.functional.mse_loss(pred,y.to(device)); loss.backward(); optimizer.step()
            total += float(loss.detach())*len(x); count += len(x)
        pred,target=predictions(net,validation,device)
        val=errors(pred,target)['rmse']
        history.append({'epoch':epoch+1,'train_mse':total/count,'val_rmse_normalized':val})
        if val < best:
            best=val
            torch.save({'head_state_dict':{k:v.detach().cpu() for k,v in net.head.state_dict().items()},
                        'config':config},output/'best.pt')
    stats={'training_wall_s':time.monotonic()-started,'cpu_process_s':time.process_time()-cpu_start,
           'peak_process_ram_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
           'peak_cuda_bytes':torch.cuda.max_memory_allocated() if device.startswith('cuda') else None,
           'temperature': 'not_collected', 'history':history}
    (output/'training.json').write_text(json.dumps(stats,indent=2,allow_nan=False)+'\n')
    # Simple standalone SVG: no plotting dependency, with axes and labels.
    points=' '.join(f'{40+i*440/max(len(history)-1,1):.1f},{180-150*h["val_rmse_normalized"]/max(max(x["val_rmse_normalized"] for x in history),1e-8):.1f}' for i,h in enumerate(history))
    (output/'validation.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="540" height="240"><rect width="540" height="240" fill="white"/><text x="40" y="20">Validation RMSE (normalized), epoch 1-{epochs}</text><path d="M40 30 V180 H490" stroke="black" fill="none"/><polyline points="{points}" fill="none" stroke="blue"/><text x="40" y="215">Values: {", ".join(format(h["val_rmse_normalized"], ".4f") for h in history)}</text></svg>')
    return stats


def evaluate(dataset, checkpoint, output, device='cpu', repo_path=DEFAULT_REPO_PATH,
             weights_path=DEFAULT_WEIGHTS_PATH, allow_fixture=False, backbone=None):
    data=load_manifest(dataset,allow_fixture)
    saved=torch.load(checkpoint,map_location='cpu',weights_only=True); cfg=saved['config']
    if cfg['dataset_sha256'] != sha256(dataset): raise ValueError('dataset changed since training')
    if not cfg['backbone_stubbed']:
        if backbone is not None:
            raise ValueError('checkpoint trained on the real pinned backbone; do not inject a stub')
        if sha256(weights_path) != cfg['weights_sha256_actual']:
            raise ValueError('DINOv2 weights changed since training')
    elif backbone is None:
        raise ValueError('checkpoint used an injected (stubbed) backbone; evaluate must be given the same one')
    output=Path(output); output.mkdir(parents=True,exist_ok=False)
    rows=[r for r in data['samples'] if r['split']=='test']; norm=cfg['normalization']; metric=cfg['metric']
    net=build_model(repo_path, weights_path, backbone)
    net.head.load_state_dict(saved['head_state_dict']); net.to(device)
    loader=DataLoader(Patches(dataset,rows,metric,norm,cfg['pixels']),batch_size=cfg['batch_size'])
    if device.startswith('cuda'): torch.cuda.synchronize()
    start=time.monotonic(); pred,_=predictions(net,loader,device)
    if device.startswith('cuda'): torch.cuda.synchronize()
    elapsed=time.monotonic()-start
    pred=pred*(norm['max']-norm['min'])+norm['min']
    target=np.array([r[metric] for r in rows]); constant=np.full(len(rows),norm['constant'])
    result={'metric':metric,'units':cfg['label_units'],'domain':data['domain'],
            'classification':'fixture_only' if data['domain']=='fixture' else 'single_seed_preliminary',
            'checkpoint_sha256':sha256(checkpoint),'dataset_sha256':sha256(dataset),
            'backbone':cfg['backbone'],'backbone_stubbed':cfg['backbone_stubbed'],
            'overall':{'dinov2':errors(pred,target),'constant':errors(constant,target)},
            'inference_including_io_ms_per_patch':elapsed/len(rows)*1000,
            'outside_training_label_range':int(np.sum((target<norm['min'])|(target>norm['max'])))}
    for field in ['site_id','terrain']:
        result[field]={}
        for key in sorted({r[field] for r in rows}):
            mask=np.array([r[field]==key for r in rows])
            result[field][key]={'dinov2':errors(pred[mask],target[mask]),'constant':errors(constant[mask],target[mask])}
    (output/'metrics.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    records=[{'patch_id':r['patch_id'],'site_id':r['site_id'],'terrain':r['terrain'],
              'target':float(y),'dinov2':float(p),'constant':norm['constant']} for r,y,p in zip(rows,target,pred)]
    (output/'predictions.json').write_text(json.dumps(records,indent=2)+'\n')
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('mode',choices=['train','evaluate'])
    p.add_argument('dataset',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--metric',choices=['Mz','Momega','Mp_sim'],default='Mz');p.add_argument('--epochs',type=int,default=5)
    p.add_argument('--batch-size',type=int,default=16);p.add_argument('--lr',type=float,default=5e-5)
    p.add_argument('--seed',type=int,default=42);p.add_argument('--device',default='cpu')
    p.add_argument('--pixels',type=int,default=DEFAULT_PIXELS)
    p.add_argument('--repo',type=Path,default=DEFAULT_REPO_PATH)
    p.add_argument('--weights',type=Path,default=DEFAULT_WEIGHTS_PATH)
    p.add_argument('--checkpoint',type=Path);p.add_argument('--allow-fixture',action='store_true')
    p.add_argument('--threads',type=int,default=2)
    a=p.parse_args();torch.set_num_threads(a.threads)
    if a.mode=='train':
        train(a.dataset,a.output,a.metric,a.epochs,a.batch_size,a.lr,a.seed,a.device,a.pixels,
              a.repo,a.weights,a.allow_fixture)
    else:
        if not a.checkpoint:p.error('--checkpoint required for evaluation')
        evaluate(a.dataset,a.checkpoint,a.output,a.device,a.repo,a.weights,a.allow_fixture)


if __name__=='__main__':main()

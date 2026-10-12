"""Separate training and held-out evaluation for a single terrain metric."""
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
from torchvision.models import resnet18

from ml.aerial_features.pipeline import validate_splits
from ml.data_readiness.audit import sha256


def normalization(rows, metric):
    vals = np.asarray([r[metric] for r in rows if r['split'] == 'train'], dtype=float)
    if len(vals) < 2 or not np.isfinite(vals).all() or vals.max() <= vals.min():
        raise ValueError('training labels need at least two finite, distinct values')
    return {'min': float(vals.min()), 'max': float(vals.max()), 'constant': float(vals.mean())}


def load_manifest(path, allow_fixture=False):
    data = json.loads(Path(path).read_text())
    if data['schema_version'] != 1 or data['status'] != 'generated':
        raise ValueError('requires a completed dataset manifest')
    if data['domain'] == 'fixture' and not allow_fixture:
        raise ValueError('test fixtures require --allow-fixture; never research evidence')
    rows = data['samples']; validate_splits(rows)
    if not rows or any(r['domain'] != data['domain'] for r in rows):
        raise ValueError('inconsistent data domain')
    if {r['split'] for r in rows} != {'train', 'val', 'test'}:
        raise ValueError('requires nonempty, separated train/val/test partitions')
    return data


class Patches(Dataset):
    def __init__(self, manifest_path, rows, metric, norm, pixels):
        self.base = Path(manifest_path).resolve().parent
        self.rows, self.metric, self.norm, self.pixels = rows, metric, norm, pixels

    def __len__(self): return len(self.rows)

    def __getitem__(self, i):
        row = self.rows[i]; path = (self.base/row['image']).resolve()
        if self.base not in path.parents or sha256(path) != row['patch_sha256']:
            raise ValueError('patch path or hash mismatch')
        with Image.open(path) as im:
            a = np.asarray(im.convert('RGB').resize((self.pixels, self.pixels), Image.BILINEAR), dtype=np.float32)
        # Explicit per-image scalar min-max adaptation; no test-fitted statistics.
        a = (a-a.min()) / max(float(a.max()-a.min()), 1.)
        raw = float(row[self.metric])
        if not np.isfinite(raw): raise ValueError('nonfinite target')
        label = (raw-self.norm['min'])/(self.norm['max']-self.norm['min'])
        return torch.from_numpy(a.transpose(2, 0, 1).copy()), torch.tensor([label], dtype=torch.float32)


def model(weights_path=None):
    net = resnet18(weights=None)
    if weights_path:
        # Explicit local, trusted state_dict only; no implicit network downloads.
        net.load_state_dict(torch.load(weights_path, map_location='cpu', weights_only=True))
    net.fc = nn.Sequential(nn.Linear(512, 256), nn.ReLU(), nn.Linear(256, 64),
                           nn.ReLU(), nn.Linear(64, 1), nn.Sigmoid())
    return net


def predictions(net, loader, device):
    net.eval(); out, targets = [], []
    with torch.no_grad():
        for x, y in loader:
            out.extend(net(x.to(device)).cpu().numpy().ravel().tolist())
            targets.extend(y.numpy().ravel().tolist())
    return np.array(out), np.array(targets)


def errors(pred, target):
    if not len(target) or not np.isfinite(pred).all() or not np.isfinite(target).all():
        raise ValueError('empty/nonfinite evaluation')
    return {'n': len(target), 'rmse': float(np.sqrt(np.mean((pred-target)**2))),
            'mae': float(np.mean(np.abs(pred-target)))}


def train(dataset, output, metric='Mz', epochs=5, batch_size=16, lr=5e-5,
          seed=42, device='cpu', pixels=256, weights_path=None, allow_fixture=False):
    if epochs < 1 or batch_size < 2 or pixels < 32 or not np.isfinite(lr) or lr <= 0:
        raise ValueError('invalid training budget')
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
    config = {'metric': metric, 'epochs': epochs, 'batch_size': batch_size, 'lr': lr,
              'seed': seed, 'device': device, 'pixels': pixels, 'optimizer': 'Adam',
              'loss': 'MSE on train-normalized labels', 'head': [512,256,64,1],
              'output': 'sigmoid', 'preprocessing': 'RGB resize bilinear; per-image scalar min-max',
              'weights': str(weights_path) if weights_path else 'random initialization',
              'weights_sha256': sha256(weights_path) if weights_path else None,
              'dataset_sha256': sha256(dataset), 'domain': data['domain'],
              'torch': str(torch.__version__), 'torchvision': str(torchvision.__version__),
              'numpy': str(np.__version__), 'git_commit': subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
              'git_dirty': bool(subprocess.check_output(['git','status','--porcelain'],text=True)),
              'normalization': norm, 'test_used_for_selection': False,
              'label_units': data['units'][metric], 'single_seed_preliminary': True}
    from ml.data_readiness.model_provenance import model_record
    config['model_provenance'] = model_record('resnet18', checkpoint=weights_path,
        preprocessing=config.get('preprocessing', 'RGB resize bilinear; ImageNet mean/std'), pixels=pixels,
        checkpoint_sha256=config.get('weights_sha256'), resolved_revision=config.get('repo_commit'))
    (output/'config.json').write_text(json.dumps(config, indent=2)+'\n')
    generator = torch.Generator().manual_seed(seed)
    training = DataLoader(Patches(dataset,tr,metric,norm,pixels), batch_size=batch_size,
                          shuffle=True, generator=generator, num_workers=0)
    validation = DataLoader(Patches(dataset,va,metric,norm,pixels), batch_size=batch_size, num_workers=0)
    net = model(weights_path).to(device); optimizer = torch.optim.Adam(net.parameters(), lr=lr)
    if device.startswith('cuda'): torch.cuda.reset_peak_memory_stats()
    started = time.monotonic(); cpu_start = time.process_time(); history=[]; best=float('inf')
    for epoch in range(epochs):
        net.train(); total=0.; count=0
        for x,y in training:
            # Avoid BatchNorm's singleton failure; still train the last sample.
            if len(x)==1: net.eval()
            else: net.train()
            optimizer.zero_grad(); pred=net(x.to(device))
            loss=nn.functional.mse_loss(pred,y.to(device)); loss.backward(); optimizer.step()
            total += float(loss.detach())*len(x); count += len(x)
        pred,target=predictions(net,validation,device)
        val=errors(pred,target)['rmse']
        history.append({'epoch':epoch+1,'train_mse':total/count,'val_rmse_normalized':val})
        if val < best:
            best=val
            torch.save({'state_dict':{k:v.detach().cpu() for k,v in net.state_dict().items()},
                        'config':config},output/'best.pt')
    stats={'training_wall_s':time.monotonic()-started,'cpu_process_s':time.process_time()-cpu_start,
           'peak_process_ram_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
           'peak_cuda_bytes':torch.cuda.max_memory_allocated() if device.startswith('cuda') else None,
           'temperature': 'not_collected', 'history':history}
    (output/'training.json').write_text(json.dumps(stats,indent=2,allow_nan=False)+'\n')
    # Simple standalone SVG: no plotting dependency, with axes and labels.
    points=' '.join(f'{40+i*440/max(len(history)-1,1):.1f},{180-150*h["val_rmse_normalized"]/max(max(x["val_rmse_normalized"] for x in history),1e-8):.1f}' for i,h in enumerate(history))
    (output/'validation.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="540" height="240"><rect width="540" height="240" fill="white"/><text x="40" y="20">Validation RMSE (normalized), epoch 1–{epochs}</text><path d="M40 30 V180 H490" stroke="black" fill="none"/><polyline points="{points}" fill="none" stroke="blue"/><text x="40" y="215">Values: {", ".join(format(h["val_rmse_normalized"], ".4f") for h in history)}</text></svg>')
    return stats


def evaluate(dataset, checkpoint, output, device='cpu', allow_fixture=False):
    data=load_manifest(dataset,allow_fixture)
    saved=torch.load(checkpoint,map_location='cpu',weights_only=True); cfg=saved['config']
    if cfg['dataset_sha256'] != sha256(dataset): raise ValueError('dataset changed since training')
    output=Path(output); output.mkdir(parents=True,exist_ok=False)
    rows=[r for r in data['samples'] if r['split']=='test']; norm=cfg['normalization']; metric=cfg['metric']
    net=model(); net.load_state_dict(saved['state_dict']); net.to(device)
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
            'overall':{'resnet18':errors(pred,target),'constant':errors(constant,target)},
            'inference_including_io_ms_per_patch':elapsed/len(rows)*1000,
            'outside_training_label_range':int(np.sum((target<norm['min'])|(target>norm['max'])))}
    for field in ['site_id','terrain']:
        result[field]={}
        for key in sorted({r[field] for r in rows}):
            mask=np.array([r[field]==key for r in rows])
            result[field][key]={'resnet18':errors(pred[mask],target[mask]),'constant':errors(constant[mask],target[mask])}
    (output/'metrics.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    records=[{'patch_id':r['patch_id'],'site_id':r['site_id'],'terrain':r['terrain'],
              'target':float(y),'resnet18':float(p),'constant':norm['constant']} for r,y,p in zip(rows,target,pred)]
    (output/'predictions.json').write_text(json.dumps(records,indent=2)+'\n')
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('mode',choices=['train','evaluate'])
    p.add_argument('dataset',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--metric',choices=['Mz','Momega','Mp_sim'],default='Mz');p.add_argument('--epochs',type=int,default=5)
    p.add_argument('--batch-size',type=int,default=16);p.add_argument('--lr',type=float,default=5e-5)
    p.add_argument('--seed',type=int,default=42);p.add_argument('--device',default='cpu')
    p.add_argument('--pixels',type=int,default=256);p.add_argument('--weights',type=Path)
    p.add_argument('--checkpoint',type=Path);p.add_argument('--allow-fixture',action='store_true')
    p.add_argument('--threads',type=int,default=2)
    a=p.parse_args();torch.set_num_threads(a.threads)
    if a.mode=='train':
        train(a.dataset,a.output,a.metric,a.epochs,a.batch_size,a.lr,a.seed,a.device,a.pixels,a.weights,a.allow_fixture)
    else:
        if not a.checkpoint:p.error('--checkpoint required for evaluation')
        evaluate(a.dataset,a.checkpoint,a.output,a.device,a.allow_fixture)


if __name__=='__main__':main()

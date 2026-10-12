#!/usr/bin/env python3
"""Fortin et al. (arXiv 2409.18253, Sec. IV-A) training protocol as a reusable cross-validation runner.

  paper_protocol_cv.py DATASET_JSON [DATASET_JSON ...] --out WORKDIR --metric Mz
        [--models resnet18 dinov2 dinov3] [--seeds 0] [--epochs N]
        [--folds-json FOLDS.json] [--views-field FIELD] [--blur-sigma-px S] [--record-fields F ...]

Protocol (paper unless marked "ours"):
- ResNet18, ImageNet initialisation, fully fine-tuned, + three-layer fully-connected head 512-256-64-1 with a sigmoid
  (ml/traversability/baseline.py::model). One network per metric.
- Labels min-max normalised with the min/max of the fold's TRAINING split only (the 90 % part). Predictions are mapped
  back to original units; RMSE/MAE are reported in original units AND in the fold's normalised units.
- Batch 256, Adam, lr 5e-5, input resized to 256x256 (bilinear, antialiased), ImageNet mean/std normalisation (ours: the
  paper does not state the pixel normalisation; ImageNet statistics match the ImageNet initialisation).
- 5-fold CV, folds grouped by --group-field (default patch_id: all views of one patch stay in one fold); inside each
  fold 90/10 train/validation, also grouped. Fold and validation membership come from a hash of (fold seed, group key),
  so two datasets with the same keys (e.g. the drone and front views of identical patches) get identical folds.
- Fixed number of epochs for every model, best-validation-RMSE checkpoint (ours: the paper does not state the epoch
  count or the selection rule; the value used is recorded in protocol.json).
- Optional (ours, the D-015 extension): DINOv2 ViT-S/14 and DINOv3 ViT-S/16, FROZEN, same 3-layer head (384-256-64-1,
  sigmoid), at 224 px (a multiple of both strides). Pooled features are standardised with the training split's
  per-dimension mean/std (otherwise DINOv3's ~6x smaller feature scale leaves the head under-trained at this lr,
  docs/knowledge_base/evaluation.md 2026-09-26). Pinned checkpoints, offline (HF_HUB_OFFLINE=1).
- --views-field FIELD: each sample may list several views of its patch (list of relative paths, or of dicts with
  'image' and optional 'sha256'/'patch_sha256'); one view is sampled at random per sample per training step (paper).
  Validation and test always use the sample's canonical 'image'.
- --folds-json: explicit (strict) folds instead of 5-fold, e.g. leave-one-location-out:
  [{"name": "test_C", "field": "site_id", "test": ["C"], "train": ["A", "D"]}, ...]  ("train" defaults to every
  value not in "test"; "val" values are optional, else a grouped 10 % of the training groups).
- --blur-sigma-px S: vertical Gaussian blur (rows only, sigma_x = 0) of every image at its STORED resolution, train and
  test alike (scripts/blur_ablation.py, paper Fig. 4).
- Constant baseline = mean of the fold's training labels.

Output (fresh WORKDIR required): protocol.json (every setting, git commit, dataset/weight hashes), cluster_map.json
(patch_id -> run_id/site_id: pass as --dataset to scripts/bootstrap_eval.py and scripts/compare_views.py), folds.json,
fold_<i>_<name>/<model>_s<seed>_ev/{predictions.json,metrics.json}, summary.json, SUMMARY.md.
Fixture datasets (domain "fixture") are refused unless --allow-fixture; their outputs are labelled fixture_only.
"""
import argparse
import copy
import hashlib
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

os.environ.setdefault('HF_HUB_OFFLINE', '1')
os.environ.setdefault('TRANSFORMERS_OFFLINE', '1')
os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG', ':4096:8')

import numpy as np  # noqa: E402
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402
from PIL import Image  # noqa: E402
from torch import nn  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# GPU courtesy (2026-10-02): the simulator renders on the same GPU and the Husky IMU updates once per rendered frame;
# training during a capture halved the IMU rate and failed three captures. Before every epoch the runner waits while a
# capture/drive process runs or the hold file exists. Pattern kept in code (not on the command line) so pgrep never
# matches this process itself.
YIELD_PATTERN = r'run_captures\.sh|tt_capture_run\.py|drive_straight_capture\.py|rae capture|drive_planned_path|follow_path'
HOLD_FILE = ROOT / 'results/20261002_paper_completion/GPU_HOLD'
_YIELD = {'enabled': True, 'waited_s': 0.0}


def wait_for_gpu():
    if not _YIELD['enabled']:
        return
    t0, said = time.time(), False
    while True:
        busy = HOLD_FILE.exists()
        if not busy:
            r = subprocess.run(['pgrep', '-f', YIELD_PATTERN], capture_output=True, text=True)
            mine = {os.getpid(), os.getppid()}
            busy = any(int(x) not in mine for x in r.stdout.split())
        if not busy:
            break
        if not said:
            print(f'    {time.strftime("%H:%M:%S", time.gmtime())} UTC yielding GPU (capture running or GPU_HOLD)',
                  flush=True)
            said = True
        time.sleep(20)
    if said:
        _YIELD['waited_s'] += time.time() - t0
        print(f'    {time.strftime("%H:%M:%S", time.gmtime())} UTC resumed', flush=True)


IMAGENET_MEAN = (0.485, 0.456, 0.406)
IMAGENET_STD = (0.229, 0.224, 0.225)
MODEL_NAMES = ('resnet18', 'dinov2', 'dinov3')


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def git_state():
    try:
        commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
        dirty = bool(subprocess.check_output(['git', 'status', '--porcelain', '--untracked-files=no'],
                                             cwd=ROOT, text=True).strip())
    except Exception:  # noqa: BLE001 - provenance only
        commit, dirty = 'unknown', None
    return commit, dirty


def hash_rank(seed, tag, key):
    return hashlib.sha256(f'{seed}:{tag}:{key}'.encode()).hexdigest()


# ----------------------------------------------------------------------------------------------------- data loading
def load_samples(dataset_paths, metric, views_field=None, allow_fixture=False):
    """Merge one or more dataset.json manifests. Each sample gets absolute canonical/view paths."""
    from ml.data_readiness.boundaries import validate_samples
    samples, meta = [], []
    for path in dataset_paths:
        path = Path(path).resolve()
        data = json.loads(path.read_text())
        domain = data.get('domain')
        if domain == 'fixture' and not allow_fixture:
            raise ValueError(f'{path}: fixture dataset requires --allow-fixture (never research evidence)')
        if domain not in {'real', 'synthetic', 'fixture'}:
            raise ValueError(f'{path}: unknown domain {domain!r}')
        validate_samples(data['samples'], metric=metric)
        base = path.parent
        for s in data['samples']:
            if s.get('domain', domain) != domain:
                raise ValueError(f'{path}: sample domain disagrees with dataset')
            if metric not in s or s[metric] is None or not np.isfinite(float(s[metric])):
                raise ValueError(f'{path}: sample {s.get("patch_id")} has no finite {metric}')
            r = dict(s)
            r['_domain'] = domain
            r['_image'] = _resolve(base, s['image'])
            r['_sha'] = s.get('patch_sha256')
            views = []
            if views_field:
                raw = s.get(views_field)
                if not raw:
                    raise ValueError(f'{path}: sample {s["patch_id"]} has no {views_field!r} list')
                for v in raw:
                    if isinstance(v, str):
                        views.append((_resolve(base, v), None))
                    else:
                        views.append((_resolve(base, v['image']), v.get('sha256', v.get('patch_sha256'))))
            r['_views'] = views
            r['_view_meta'] = [({} if isinstance(v, str) else {k: x for k, x in v.items()
                                                                if isinstance(x, (int, float, str, bool))})
                               for v in (s.get(views_field) or [])] if views_field else []
            samples.append(r)
        meta.append({'path': str(path), 'sha256': sha256_file(path), 'domain': domain,
                     'n_samples': len(data['samples']), 'units': data.get('units', {}).get(metric)})
    ids = [s['patch_id'] for s in samples]
    if len(ids) != len(set(ids)):
        raise ValueError('duplicate patch_id across the merged datasets')
    if len({m['domain'] for m in meta}) != 1:
        raise ValueError('cannot mix domains (fixture/real/synthetic) in one evaluation')
    labels = np.array([float(s[metric]) for s in samples])
    if np.ptp(labels) == 0:
        raise ValueError('zero-variance labels cannot establish model skill')
    return samples, meta


def _resolve(base, rel):
    p = (base / rel).resolve()
    if base not in p.parents:
        raise ValueError(f'patch path escapes the dataset directory: {rel}')
    return p


def vertical_gaussian_kernel(sigma):
    """1-D Gaussian, radius ceil(4 sigma), normalised to sum 1."""
    radius = max(1, int(math.ceil(4 * sigma)))
    x = np.arange(-radius, radius + 1, dtype=np.float64)
    k = np.exp(-0.5 * (x / sigma) ** 2)
    return (k / k.sum()).astype(np.float32)


def blur_vertical(img_chw, sigma):
    """Blur rows only (sigma_x = 0): image top = robot forward, so this blurs along the travel direction.
    Reflect padding; img_chw float tensor (C,H,W)."""
    if sigma <= 0:
        return img_chw
    k = torch.from_numpy(vertical_gaussian_kernel(sigma))
    r = (len(k) - 1) // 2
    x = img_chw.unsqueeze(0)  # 1,C,H,W
    pad_mode = 'reflect' if r < x.shape[2] else 'replicate'
    x = F.pad(x, (0, 0, r, r), mode=pad_mode)
    w = k.view(1, 1, -1, 1).repeat(x.shape[1], 1, 1, 1)
    return F.conv2d(x, w, groups=x.shape[1]).squeeze(0)


class ImageStore:
    """Every unique image loaded once (hash-checked), optionally blurred, kept as float16 (C,H,W) in [0,1]."""

    def __init__(self, blur_sigma_px=0.0):
        self.blur = float(blur_sigma_px)
        self.index, self.tensors = {}, []

    def add(self, path, sha=None):
        key = str(path)
        if key in self.index:
            return self.index[key]
        raw = Path(path).read_bytes()
        if sha is not None and hashlib.sha256(raw).hexdigest() != sha:
            raise ValueError(f'patch hash mismatch: {path}')
        with Image.open(path) as im:
            a = np.asarray(im.convert('RGB'), dtype=np.float32) / 255.0
        t = torch.from_numpy(a.transpose(2, 0, 1).copy())
        t = blur_vertical(t, self.blur)
        if self.tensors and t.shape != self.tensors[0].shape:
            raise ValueError(f'mixed stored patch sizes ({tuple(t.shape)} vs {tuple(self.tensors[0].shape)})')
        self.index[key] = len(self.tensors)
        self.tensors.append(t.to(torch.float16))
        return self.index[key]

    def stack(self, device):
        return torch.stack(self.tensors).to(device)


def to_model_input(batch_u, pixels):
    """(B,3,h,w) [0,1] -> resized (antialiased bilinear) + ImageNet-normalised (B,3,pixels,pixels) float32."""
    x = batch_u.float()
    if x.shape[-1] != pixels or x.shape[-2] != pixels:
        x = F.interpolate(x, size=(pixels, pixels), mode='bilinear', align_corners=False, antialias=True)
    mean = torch.tensor(IMAGENET_MEAN, device=x.device).view(1, 3, 1, 1)
    std = torch.tensor(IMAGENET_STD, device=x.device).view(1, 3, 1, 1)
    return (x - mean) / std


# ---------------------------------------------------------------------------------------------------------- folds
def make_kfold(samples, group_field, n_folds, fold_seed, val_fraction):
    from ml.data_readiness.boundaries import validate_samples, validate_folds
    validate_samples(samples, group_fields=(group_field,))
    if n_folds < 2 or not 0 < val_fraction < 1:
        raise ValueError('invalid fold count or validation fraction')
    keys = sorted({str(s[group_field]) for s in samples})
    if len(keys) < n_folds:
        raise ValueError(f'{len(keys)} groups < {n_folds} folds')
    order = sorted(keys, key=lambda k: hash_rank(fold_seed, 'fold', k))
    fold_of = {k: i % n_folds for i, k in enumerate(order)}
    folds = []
    for f in range(n_folds):
        test_keys = {k for k in keys if fold_of[k] == f}
        train_keys = [k for k in keys if fold_of[k] != f]
        val_keys = _val_split(train_keys, fold_seed, f, val_fraction)
        folds.append({'name': f'k{f}', 'test_keys': sorted(test_keys), 'val_keys': sorted(val_keys),
                      'train_keys': sorted(set(train_keys) - val_keys), 'group_field': group_field})
    validate_folds(folds)
    return folds


def _val_split(train_keys, fold_seed, tag, val_fraction):
    n_val = max(1, int(round(val_fraction * len(train_keys))))
    if n_val >= len(train_keys):
        raise ValueError('validation split would leave no training groups')
    order = sorted(train_keys, key=lambda k: hash_rank(fold_seed, f'val{tag}', k))
    return set(order[:n_val])


def make_explicit_folds(samples, spec, group_field, fold_seed, val_fraction):
    """Strict folds (e.g. leave-one-location-out). Groups never straddle train/val (grouped 10 % val)."""
    from ml.data_readiness.boundaries import validate_samples, validate_folds
    validate_samples(samples, group_fields=(group_field,))
    folds = []
    for i, f in enumerate(spec):
        field = f.get('field', 'run_id')
        validate_samples(samples, group_fields=(field, group_field))
        for role_name in ('train', 'val', 'test'):
            values_list = f.get(role_name, [])
            if len(values_list) != len(set(map(str, values_list))):
                raise ValueError('duplicate group IDs in explicit fold')
        values = {str(s[field]) for s in samples}
        test_v = {str(v) for v in f['test']}
        unknown = test_v - values
        if unknown:
            raise ValueError(f'fold {f.get("name", i)}: test values not in data: {sorted(unknown)}')
        train_v = {str(v) for v in f['train']} if 'train' in f else values - test_v - {str(v) for v in f.get('val', [])}
        val_v = {str(v) for v in f.get('val', [])}
        if (train_v & test_v) or (val_v & test_v) or (train_v & val_v):
            raise ValueError(f'fold {f.get("name", i)}: train/val/test values overlap')
        role = {}
        for s in samples:
            v = str(s[field])
            role_s = 'test' if v in test_v else 'val' if v in val_v else 'train' if v in train_v else None
            if role_s is None:
                continue
            g = str(s[group_field])
            if role.get(g, role_s) != role_s:
                raise ValueError(f'group {g} straddles {role[g]} and {role_s}')
            role[g] = role_s
        train_keys = sorted(k for k, r in role.items() if r == 'train')
        test_keys = sorted(k for k, r in role.items() if r == 'test')
        val_keys = sorted(k for k, r in role.items() if r == 'val')
        if not val_keys:
            val_set = _val_split(train_keys, fold_seed, f'x{i}', val_fraction)
            val_keys = sorted(val_set)
            train_keys = sorted(set(train_keys) - val_set)
        folds.append({'name': f.get('name', f'x{i}'), 'test_keys': test_keys, 'val_keys': val_keys,
                      'train_keys': train_keys, 'group_field': group_field, 'spec': f})
    validate_folds(folds)
    return folds


# --------------------------------------------------------------------------------------------------------- models
def head(in_dim):
    return nn.Sequential(nn.Linear(in_dim, 256), nn.ReLU(), nn.Linear(256, 64), nn.ReLU(),
                         nn.Linear(64, 1), nn.Sigmoid())


def resnet18_model(weights):
    from ml.traversability.baseline import model  # 512-256-64-1 sigmoid head on an ImageNet ResNet18
    return model(weights)


def dino_extractor(name, device, revision=None):
    """Return (forward(x)->(B,384) pooled features, metadata) for a frozen pinned backbone."""
    if name == 'dinov2':
        from ml.dinov2 import features as fx
        net = fx.load_backbone(fx.DEFAULT_REPO_PATH, fx.DEFAULT_WEIGHTS_PATH).to(device).eval()
        meta = {'variant': fx.VARIANT, 'weights_path': str(fx.DEFAULT_WEIGHTS_PATH),
                'weights_sha256': sha256_file(fx.DEFAULT_WEIGHTS_PATH), 'repo_commit': fx.REPO_COMMIT}
    else:
        from ml.dinov3 import features as fx
        net = fx.load_backbone(fx.DEFAULT_MODEL, revision=revision).to(device).eval()
        meta = {'variant': fx.DEFAULT_MODEL, 'requested_revision': revision, 'hf_offline': os.environ.get('HF_HUB_OFFLINE'),
                'hf_commit': getattr(net.config, '_commit_hash', None)}
    for p in net.parameters():
        p.requires_grad_(False)

    def forward(x):
        with torch.no_grad():
            return fx.pooled_features(net, x).float()
    return forward, net, meta


def predict_resnet(net, imgs, idx, pixels, bs=256):
    net.eval()
    out = []
    with torch.no_grad():
        for i in range(0, len(idx), bs):
            out.append(net(to_model_input(imgs[idx[i:i + bs]], pixels)).squeeze(1))
    return torch.cat(out).cpu().numpy().astype(np.float64)


def train_one(kind, fold_rows, labels_n, imgs, feats, args, seed, device, n_img_views, extra_idx=None, keep_state=None):
    """Train one model on one fold. fold_rows: dict split -> list of (canonical_idx, [view idx...]).
    Returns (best normalised predictions on test canonical images, history, best_epoch).
    keep_state (dict, optional): receives the best-validation state_dict on the CPU (scripts/paper_final_train.py)."""
    g = torch.Generator().manual_seed(seed)
    torch.manual_seed(seed)
    np_rng = np.random.default_rng(seed)
    tr, va, te = fold_rows['train'], fold_rows['val'], fold_rows['test']
    y_tr = torch.tensor(labels_n['train'], dtype=torch.float32, device=device)
    y_va = np.asarray(labels_n['val'])
    if kind == 'resnet18':
        net = resnet18_model(args.resnet_weights).to(device)
        pixels = args.pixels
        params = net.parameters()
    else:
        mu, sd = feats['mu'], feats['sd']
        net = head(feats['all'].shape[1]).to(device)
        params = net.parameters()
    opt = torch.optim.Adam(params, lr=args.lr)
    best, best_state, best_epoch, history = float('inf'), None, -1, []

    def feat_of(idx):
        return (feats['all'][idx] - mu) / sd

    for epoch in range(args.epochs):
        wait_for_gpu()
        net.train()
        perm = torch.randperm(len(tr), generator=g).numpy()
        tot, cnt = 0.0, 0
        for b0 in range(0, len(perm), args.batch_size):
            bi = perm[b0:b0 + args.batch_size]
            if len(bi) < 2:  # BatchNorm cannot train on one sample; it is drawn again next epoch
                continue
            # one view per sample per step (paper); canonical image when the sample has no view list
            idx = torch.tensor([tr[j][1][np_rng.integers(len(tr[j][1]))] if tr[j][1] else tr[j][0] for j in bi],
                               device=device)
            if kind == 'resnet18':
                x = to_model_input(imgs[idx], pixels)
                pred = net(x).squeeze(1)
            else:
                pred = net(feat_of(idx)).squeeze(1)
            loss = F.mse_loss(pred, y_tr[torch.as_tensor(bi, device=device)])
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            tot += float(loss.detach()) * len(bi)
            cnt += len(bi)
        vidx = torch.tensor([r[0] for r in va], device=device)
        if kind == 'resnet18':
            pv = predict_resnet(net, imgs, vidx, pixels)
        else:
            net.eval()
            with torch.no_grad():
                pv = net(feat_of(vidx)).squeeze(1).cpu().numpy().astype(np.float64)
        v_rmse = float(np.sqrt(np.mean((pv - y_va) ** 2)))
        history.append({'epoch': epoch + 1, 'train_mse_norm': tot / max(cnt, 1), 'val_rmse_norm': v_rmse})
        if v_rmse < best:
            best, best_epoch = v_rmse, epoch + 1
            best_state = copy.deepcopy({k: v.detach() for k, v in net.state_dict().items()})
    net.load_state_dict(best_state)
    tidx = torch.tensor([r[0] for r in te], device=device)
    if kind == 'resnet18':
        pt = predict_resnet(net, imgs, tidx, args.pixels)
    else:
        net.eval()
        with torch.no_grad():
            pt = net(feat_of(tidx)).squeeze(1).cpu().numpy().astype(np.float64)
    px = None
    if extra_idx:
        eidx = torch.tensor(extra_idx, device=device)
        if kind == 'resnet18':
            px = predict_resnet(net, imgs, eidx, args.pixels)
        else:
            with torch.no_grad():
                px = net(feat_of(eidx)).squeeze(1).cpu().numpy().astype(np.float64)
    if keep_state is not None:
        keep_state['state_dict'] = {k: v.detach().cpu().clone() for k, v in best_state.items()}
    del net, opt, best_state
    if extra_idx is not None:
        return pt, history, best_epoch, best, px
    return pt, history, best_epoch, best


def errs(p, a):
    p, a = np.asarray(p, float), np.asarray(a, float)
    return {'n': int(len(a)), 'rmse': float(np.sqrt(np.mean((p - a) ** 2))), 'mae': float(np.mean(np.abs(p - a)))}


# ----------------------------------------------------------------------------------------------------------- main
def build_parser():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('datasets', nargs='+', type=Path, help='one or more dataset.json (merged)')
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--metric', default='Mz', help='label field, e.g. Mz, Momega, Mp_sim')
    ap.add_argument('--models', nargs='+', choices=MODEL_NAMES, default=['resnet18'])
    ap.add_argument('--dinov3-revision', default=None, help='cached HF revision; recorded, never downloaded')
    ap.add_argument('--seeds', type=int, nargs='+', default=[0])
    ap.add_argument('--epochs', type=int, default=60)
    ap.add_argument('--batch-size', type=int, default=256)
    ap.add_argument('--lr', type=float, default=5e-5)
    ap.add_argument('--pixels', type=int, default=256, help='ResNet18 input size (paper 256)')
    ap.add_argument('--dino-pixels', type=int, default=224, help='DINO input (multiple of 14 and 16)')
    ap.add_argument('--n-folds', type=int, default=5)
    ap.add_argument('--fold-seed', type=int, default=0)
    ap.add_argument('--val-fraction', type=float, default=0.1)
    ap.add_argument('--group-field', default='patch_id')
    ap.add_argument('--folds-json', type=Path, help='explicit strict folds instead of k-fold')
    ap.add_argument('--views-field', default=None)
    ap.add_argument('--blur-sigma-px', type=float, default=0.0)
    ap.add_argument('--record-fields', nargs='*', default=[])
    ap.add_argument('--test-all-views', action='store_true',
                    help='also predict EVERY view of each test sample (views_predictions.json, with the view fields, '
                         'e.g. camera_distance_m) -- for the distance ablation E2')
    ap.add_argument('--resnet-weights', type=Path,
                    default=ROOT / 'models/pretrained/resnet18_imagenet1k_v1.pth')
    ap.add_argument('--device', default='cuda')
    ap.add_argument('--threads', type=int, default=4)
    ap.add_argument('--allow-fixture', action='store_true')
    ap.add_argument('--note', default='', help='free text recorded in protocol.json')
    ap.add_argument('--no-yield', action='store_true', help='do not pause for captures / GPU_HOLD (tests)')
    return ap


def main(argv=None):
    args = build_parser().parse_args(argv)
    torch.set_num_threads(args.threads)
    if args.epochs < 1 or args.batch_size < 2 or not 0 < args.val_fraction < 0.5 or args.blur_sigma_px < 0:
        raise ValueError('invalid budget/fraction/blur')
    if len(set(args.seeds)) != len(args.seeds):
        raise ValueError('seeds must be unique')
    if 'resnet18' in args.models and not Path(args.resnet_weights).exists():
        raise ValueError('ResNet18 needs local ImageNet weights (--resnet-weights)')
    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.deterministic = True
    torch.use_deterministic_algorithms(True, warn_only=True)
    device = torch.device(args.device)
    started = time.time()

    samples, meta = load_samples(args.datasets, args.metric, args.views_field, args.allow_fixture)
    domain = meta[0]['domain']
    work = args.out.resolve()
    work.mkdir(parents=True, exist_ok=False)

    if args.folds_json:
        folds = make_explicit_folds(samples, json.loads(args.folds_json.read_text()), args.group_field,
                                    args.fold_seed, args.val_fraction)
    else:
        folds = make_kfold(samples, args.group_field, args.n_folds, args.fold_seed, args.val_fraction)
    tested = [k for f in folds for k in f['test_keys']]
    if len(tested) != len(set(tested)):
        raise ValueError('a group is tested in more than one fold')

    store = ImageStore(args.blur_sigma_px)
    for s in samples:
        s['_ci'] = store.add(s['_image'], s['_sha'])
        s['_vi'] = [store.add(p, h) for p, h in s['_views']]
    imgs = store.stack(device)
    n_views = [len(s['_vi']) for s in samples]

    commit, dirty = git_state()
    protocol = {k: (str(v) if isinstance(v, Path) else v) for k, v in vars(args).items()}
    protocol.update({
        'git_commit': commit, 'git_dirty_tracked': dirty, 'datasets': meta, 'domain': domain,
        'classification': 'fixture_only' if domain == 'fixture' else 'evaluation_output_not_evidence_until_checked',
        'resnet_weights_sha256': sha256_file(args.resnet_weights) if 'resnet18' in args.models else None,
        'source_sha256': sha256_file(__file__), 'torch': torch.__version__,
        'n_samples': len(samples), 'n_unique_images': len(store.tensors),
        'stored_patch_shape': list(store.tensors[0].shape),
        'views_per_sample': {'min': min(n_views), 'max': max(n_views), 'mean': float(np.mean(n_views))},
        'protocol': {
            'backbone_resnet18': 'ImageNet init (local weights), fully fine-tuned; head 512-256-64-1 + sigmoid',
            'backbone_dino': 'frozen, mean-pooled patch tokens standardised on the training split; head 384-256-64-1 + sigmoid',
            'optimizer': 'Adam', 'loss': 'MSE on train-min-max-normalised labels',
            'label_normalisation': 'min-max over the fold training split (90 % part) only',
            'pixel_preprocessing': 'stored patch -> optional vertical blur -> antialiased bilinear resize -> ImageNet mean/std',
            'selection': 'best validation RMSE (normalised) over a fixed number of epochs; test never used',
            'constant_baseline': 'mean of the fold training labels',
            'folds': 'explicit (--folds-json)' if args.folds_json else f'{args.n_folds}-fold grouped by {args.group_field}',
            'view_sampling': (f'one of {args.views_field} per sample per step' if args.views_field
                              else 'canonical image only'),
            'eval_view': 'canonical image'}})
    (work / 'protocol.json').write_text(json.dumps(protocol, indent=2))
    (work / 'cluster_map.json').write_text(json.dumps({'domain': domain, 'samples': [
        {'patch_id': s['patch_id'], 'run_id': s['run_id'], 'site_id': s.get('site_id'),
         'location': s.get('location')} for s in samples]}, indent=1))
    (work / 'folds.json').write_text(json.dumps(
        [{k: v for k, v in f.items()} for f in folds], indent=1))
    print(f'{len(samples)} samples, {len(store.tensors)} images, {len(folds)} folds, models {args.models}, '
          f'seeds {args.seeds}, epochs {args.epochs}', flush=True)

    # Frozen DINO features: computed once on every stored image (blur already applied).
    feats_all = {}
    _YIELD['enabled'] = not args.no_yield
    for m in args.models:
        wait_for_gpu() if m != 'resnet18' else None
        if m == 'resnet18':
            continue
        fwd, net, dmeta = dino_extractor(m, device, revision=args.dinov3_revision) if m == 'dinov3' and args.dinov3_revision else dino_extractor(m, device)
        chunks = []
        for i in range(0, len(imgs), 256):
            chunks.append(fwd(to_model_input(imgs[i:i + 256], args.dino_pixels)))
        feats_all[m] = torch.cat(chunks)
        if not torch.isfinite(feats_all[m]).all():
            raise ValueError(f'nonfinite {m} features')
        protocol.setdefault('dino', {})[m] = dmeta
        del net
        torch.cuda.empty_cache() if device.type == 'cuda' else None
    if feats_all:
        (work / 'protocol.json').write_text(json.dumps(protocol, indent=2))

    by_key = {}
    for s in samples:
        by_key.setdefault(str(s[args.group_field]), []).append(s)

    pooled = {m: {sd: [] for sd in args.seeds} for m in args.models}
    pooled_const = []
    fold_rows_out = []
    for fi, f in enumerate(folds):
        rows = {sp: [s for k in f[f'{sp}_keys'] for s in by_key[k]] for sp in ('train', 'val', 'test')}
        if any(len(rows[sp]) == 0 for sp in rows) or len(rows['train']) < 2:
            raise ValueError(f'fold {f["name"]}: empty partition')
        ytr = np.array([float(s[args.metric]) for s in rows['train']])
        lo, hi = float(ytr.min()), float(ytr.max())
        if hi <= lo:
            raise ValueError(f'fold {f["name"]}: zero-variance training labels')
        const = float(ytr.mean())
        norm = lambda v: (np.asarray(v, float) - lo) / (hi - lo)  # noqa: E731
        labels_n = {sp: norm([float(s[args.metric]) for s in rows[sp]]) for sp in rows}
        fold_rows = {sp: [(s['_ci'], s['_vi']) for s in rows[sp]] for sp in rows}
        target = np.array([float(s[args.metric]) for s in rows['test']])
        fdir = work / f'fold_{fi}_{f["name"]}'
        fdir.mkdir()
        counts = {sp: len(rows[sp]) for sp in rows}
        frow = {'fold': fi, 'name': f['name'], 'counts': counts, 'norm': {'min': lo, 'max': hi, 'constant': const},
                'constant': errs(np.full(len(target), const), target), 'models': {}}
        pooled_const += [(s['patch_id'], const, float(t)) for s, t in zip(rows['test'], target)]
        for m in args.models:
            feats = None
            if m != 'resnet18':
                tr_idx = sorted({i for s in rows['train'] for i in (s['_vi'] or [s['_ci']])})
                ft = feats_all[m][torch.tensor(tr_idx, device=device)]
                feats = {'all': feats_all[m], 'mu': ft.mean(0, keepdim=True),
                         'sd': ft.std(0, keepdim=True).clamp_min(1e-6)}
            for seed in args.seeds:
                t0 = time.time()
                extra = ([i for s in rows['test'] for i in s['_vi']] if args.test_all_views else None)
                outs = train_one(m, fold_rows, labels_n, imgs, feats, args, seed, device, n_views, extra)
                pn, hist, best_ep, best_val = outs[:4]
                pred = pn * (hi - lo) + lo
                if not np.isfinite(pred).all():
                    raise ValueError('nonfinite predictions')
                ev = fdir / f'{m}_s{seed}_ev'
                ev.mkdir()
                recs = []
                for s, t, p, q in zip(rows['test'], target, pred, pn):
                    r = {'patch_id': s['patch_id'], 'run_id': s['run_id'], 'site_id': s.get('site_id'),
                         'terrain': s.get('terrain'), 'target': float(t), m: float(p), 'constant': const,
                         'target_norm': float((t - lo) / (hi - lo)), 'pred_norm': float(q)}
                    for fld in args.record_fields:
                        r[fld] = s.get(fld)
                    recs.append(r)
                (ev / 'predictions.json').write_text(json.dumps(recs, indent=1))
                if args.test_all_views:
                    px = outs[4] * (hi - lo) + lo
                    vrecs, k = [], 0
                    for s_, t_ in zip(rows['test'], target):
                        for j, meta_ in enumerate(s_['_view_meta']):
                            vrecs.append({'patch_id': s_['patch_id'], 'run_id': s_['run_id'], 'view': j,
                                          'target': float(t_), m: float(px[k]), 'constant': const,
                                          **{kk: vv for kk, vv in meta_.items() if kk not in ('target', m)}})
                            k += 1
                    if k != len(px):
                        raise ValueError('view prediction count mismatch')
                    (ev / 'views_predictions.json').write_text(json.dumps(vrecs, indent=1))
                met = {'model': m, 'seed': seed, 'metric': args.metric, 'domain': domain,
                       'classification': protocol['classification'], 'fold': f['name'], 'counts': counts,
                       'norm': frow['norm'], 'best_epoch': best_ep, 'best_val_rmse_norm': best_val,
                       'test': errs(pred, target), 'test_norm': errs(pn, norm(target)),
                       'constant': frow['constant'],
                       'outside_training_range': int(np.sum((target < lo) | (target > hi))),
                       'wall_s': time.time() - t0, 'history': hist}
                (ev / 'metrics.json').write_text(json.dumps(met, indent=1))
                frow['models'][f'{m}_s{seed}'] = {'rmse': met['test']['rmse'], 'best_epoch': best_ep,
                                                  'wall_s': met['wall_s']}
                pooled[m][seed] += [(s['patch_id'], float(p), float(t), float(q), float((t - lo) / (hi - lo)))
                                    for s, t, p, q in zip(rows['test'], target, pred, pn)]
                print(f'  fold {f["name"]} {m} s{seed}: test RMSE {met["test"]["rmse"]:.4f} '
                      f'(const {frow["constant"]["rmse"]:.4f}) best epoch {best_ep}/{args.epochs} '
                      f'{met["wall_s"]:.0f}s', flush=True)
        fold_rows_out.append(frow)

    # Pooled out-of-fold summary (every tested sample once per seed).
    n_test = len(pooled_const)
    ct = np.array([c for _, c, _ in pooled_const]); tt = np.array([t for _, _, t in pooled_const])
    summary = {'n_tested': n_test, 'metric': args.metric, 'domain': domain,
               'classification': protocol['classification'],
               'label_sd_tested': float(np.std(tt)), 'constant': errs(ct, tt), 'models': {}}
    for m in args.models:
        per_seed = []
        for seed, recs in pooled[m].items():
            if len(recs) != n_test:
                raise ValueError('incomplete out-of-fold coverage')
            p = np.array([r[1] for r in recs]); t = np.array([r[2] for r in recs])
            per_seed.append({'seed': seed, **errs(p, t),
                             'rmse_norm': errs([r[3] for r in recs], [r[4] for r in recs])['rmse']})
        summary['models'][m] = {'rmse_mean_over_seeds': float(np.mean([s['rmse'] for s in per_seed])),
                                'mae_mean_over_seeds': float(np.mean([s['mae'] for s in per_seed])),
                                'rmse_norm_mean_over_seeds': float(np.mean([s['rmse_norm'] for s in per_seed])),
                                'per_seed': per_seed}
    summary['per_fold'] = fold_rows_out
    summary['wall_s'] = time.time() - started
    summary['gpu_yield_wait_s'] = _YIELD['waited_s']
    (work / 'summary.json').write_text(json.dumps(summary, indent=2, allow_nan=False))
    lines = [f'# Paper-protocol CV — {args.metric} ({domain}{", FIXTURE ONLY" if domain == "fixture" else ""})', '',
             f'{n_test} tested samples, {len(folds)} folds, seeds {args.seeds}, {args.epochs} epochs. '
             f'Pooled out-of-fold, original units. Not yet bootstrapped: run scripts/bootstrap_eval.py '
             f'{work} --dataset {work}/cluster_map.json', '',
             '| model | RMSE | MAE | RMSE (fold-normalised) |', '|---|---|---|---|',
             f'| constant (train mean) | {summary["constant"]["rmse"]:.4f} | {summary["constant"]["mae"]:.4f} | |']
    for m, d in summary['models'].items():
        lines.append(f'| {m} | {d["rmse_mean_over_seeds"]:.4f} | {d["mae_mean_over_seeds"]:.4f} | '
                     f'{d["rmse_norm_mean_over_seeds"]:.4f} |')
    (work / 'SUMMARY.md').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines), flush=True)
    return summary


if __name__ == '__main__':
    main()

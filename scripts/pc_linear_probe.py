#!/usr/bin/env python3
"""Linear-probe DIAGNOSTIC for the frozen backbones (workstream E, 2026-09-26).

Why: in the H5 runs (scripts/loro_cv.py, fixed protocol lr 5e-5, 40 epochs, MLP head on
raw pooled features) the DINOv3 head is still improving at epoch 40 (train MSE ~5x
DINOv2's), so "DINOv3 < DINOv2" there may be an optimisation artefact of the protocol,
not a property of the features. This script removes the optimiser from the comparison:
frozen pooled features -> per-fold standardisation -> closed-form ridge regression, with
the ridge penalty chosen on the fold's VALIDATION runs only (never the test run).

  pc_linear_probe.py DATASET_NAME OUT_DIR (--loro | --folds FOLDS_JSON) [--device cuda]

Backbones (all frozen, 64 px patch resized bilinear to 224 px, ImageNet mean/std, exactly
as the regressors do): dinov2 (ml/dinov2/features.py, mean of x_norm_patchtokens),
dinov3 (ml/dinov3/features.py, mean of patch tokens; HF_HUB_OFFLINE=1), resnet18
(ImageNet weights, 512-d global-average-pooled penultimate layer, NOT fine-tuned).

Folds: --loro reproduces scripts/loro_cv.py exactly (test = one run, val = next sorted
run, train = the rest); --folds takes a scripts/split_cv.py FOLDS_JSON. Constant = mean
label of the fold's training runs (as loro_cv/split_cv). Cluster bootstrap by run of
(probe - constant) RMSE/MAE. Writes OUT_DIR/probe_predictions.json, probe_summary.json,
PROBE.md. A fresh OUT_DIR is required. This is a diagnostic, not the H5 protocol.
"""
import argparse
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import torch
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
_spec = importlib.util.spec_from_file_location('pc_eval_report', ROOT / 'scripts' / 'pc_eval_report.py')
rep = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rep)
PIXELS = 224
ALPHAS = [10.0 ** k for k in np.arange(-2, 5.01, 0.5)]


def load_rgb(path):
    with Image.open(path) as im:
        return np.asarray(im.convert('RGB').resize((PIXELS, PIXELS), Image.BILINEAR), dtype=np.uint8)


def extract(name, paths, device):
    if name == 'dinov2':
        from ml.dinov2 import features as F
        net = F.load_backbone()
    elif name == 'dinov3':
        from ml.dinov3 import features as F
        net = F.load_backbone()
    else:
        from ml.dinov2 import features as F   # same ImageNet mean/std preprocessing
        from torchvision.models import resnet18
        net = resnet18(weights=None)
        net.load_state_dict(torch.load(ROOT / 'models/pretrained/resnet18_imagenet1k_v1.pth', map_location='cpu'))
        net.fc = torch.nn.Identity()
    net.eval().to(device)
    out = []
    with torch.no_grad():
        for i in range(0, len(paths), 32):
            x = torch.stack([F.preprocess(load_rgb(p), PIXELS) if name != 'resnet18'
                             else _imagenet(load_rgb(p)) for p in paths[i:i + 32]]).to(device)
            f = net(x) if name == 'resnet18' else F.pooled_features(net, x)
            out.append(f.float().cpu().numpy())
    X = np.concatenate(out)
    if not np.isfinite(X).all():
        raise SystemExit(f'nonfinite {name} features')
    return X


def _imagenet(a):
    a = a.astype(np.float32) / 255.0
    a = (a - np.array([0.485, 0.456, 0.406], np.float32)) / np.array([0.229, 0.224, 0.225], np.float32)
    return torch.from_numpy(a.transpose(2, 0, 1).copy())


def ridge_fit(X, y, alpha):
    mu, sd = X.mean(0), X.std(0) + 1e-8
    Z = (X - mu) / sd
    ym = y.mean()
    w = np.linalg.solve(Z.T @ Z + alpha * np.eye(Z.shape[1]), Z.T @ (y - ym))
    return lambda Xn: ((Xn - mu) / sd) @ w + ym


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('dataset_name')
    ap.add_argument('out', type=Path)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--loro', action='store_true')
    g.add_argument('--folds', type=Path)
    ap.add_argument('--backbones', nargs='+', default=['resnet18', 'dinov2', 'dinov3'])
    ap.add_argument('--device', default='cuda')
    ap.add_argument('--n-boot', type=int, default=5000)
    a = ap.parse_args()
    ds_dir = ROOT / 'datasets' / a.dataset_name
    dj = ds_dir / 'dataset' / 'dataset.json'
    data = json.loads(dj.read_text())
    labels = json.loads((ds_dir / 'surface_labels.json').read_text())['labels']
    S = data['samples']
    for s in S:
        if hashlib.sha256((dj.parent / s['image']).read_bytes()).hexdigest() != s['patch_sha256']:
            raise SystemExit('patch hash mismatch')
    runs = sorted({s['run_id'] for s in S})
    if a.loro:
        folds = [{'name': r, 'test': [r], 'val': [runs[(i + 1) % len(runs)]],
                  'train': [u for u in runs if u not in (r, runs[(i + 1) % len(runs)])]}
                 for i, r in enumerate(runs)]
    else:
        folds = json.loads(a.folds.read_text())
    a.out.mkdir(parents=True, exist_ok=False)
    y = np.array([s['Mz'] for s in S]); run = np.array([s['run_id'] for s in S])
    feats = {b: extract(b, [dj.parent / s['image'] for s in S], a.device) for b in a.backbones}
    rows = {}
    chosen = {b: [] for b in a.backbones}
    for f in folds:
        tr, va, te = (np.isin(run, f[k]) for k in ('train', 'val', 'test'))
        const = float(y[tr].mean())
        for i in np.flatnonzero(te):
            rows[S[i]['patch_id']] = {'run': S[i]['run_id'], 'target': float(y[i]), 'constant': const,
                                      'surface': labels[S[i]['patch_id']]['surface'], 'fold': f['name']}
        for b in a.backbones:
            X = feats[b]
            errs = [np.sqrt(np.mean((ridge_fit(X[tr], y[tr], al)(X[va]) - y[va]) ** 2)) for al in ALPHAS]
            al = ALPHAS[int(np.argmin(errs))]
            chosen[b].append({'fold': f['name'], 'alpha': al, 'val_rmse': float(min(errs))})
            pred = ridge_fit(X[tr], y[tr], al)(X[te])
            for i, p in zip(np.flatnonzero(te), pred):
                rows[S[i]['patch_id']][f'probe_{b}'] = float(p)
    allrows = list(rows.values())
    models = [f'probe_{b}' for b in a.backbones]
    overall = rep.boot_diff(allrows, models, a.n_boot)
    per_surface = {}
    for surf in ('smooth', 'fine_gravel', 'coarse_rock', 'boundary'):
        rs = [r for r in allrows if r['surface'] == surf]
        if len(rs) >= 3 and len({r['run'] for r in rs}) >= 2:
            res = rep.boot_diff(rs, models, a.n_boot)
            for m in models:
                res[m]['mean_pred'] = float(np.mean([r[m] for r in rs]))
            res['constant']['mean_target'] = float(np.mean([r['target'] for r in rs]))
            per_surface[surf] = res
    fstats = {b: {'mean_l2_norm': float(np.linalg.norm(feats[b], axis=1).mean()),
                  'mean_per_dim_std': float(feats[b].std(0).mean())} for b in a.backbones}
    summ = {'dataset': a.dataset_name, 'dataset_sha256': hashlib.sha256(dj.read_bytes()).hexdigest(),
            'folds': folds, 'alphas': ALPHAS, 'chosen_alpha': chosen, 'feature_stats': fstats,
            'overall': overall, 'per_surface': per_surface, 'n': len(allrows), 'n_boot': a.n_boot,
            'status': 'diagnostic_not_H5_protocol',
            'source_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (a.out / 'probe_summary.json').write_text(json.dumps(summ, indent=2, allow_nan=False))
    (a.out / 'probe_predictions.json').write_text(json.dumps(rows, indent=2, allow_nan=False))
    L = [f'# Linear-probe diagnostic: {a.dataset_name} ({len(allrows)} test samples, '
         f'{"LORO" if a.loro else a.folds.name})', '',
         'Frozen pooled features, standardised on the training runs, ridge penalty chosen on the validation runs; '
         f'cluster bootstrap by run, {a.n_boot} resamples. DIAGNOSTIC, not the H5 protocol.', '',
         '| probe | RMSE | RMSE − const [95% CI] | MAE − const [95% CI] | feature mean L2 norm | mean per-dim sd |',
         '|---|---|---|---|---|---|']
    for b, m in zip(a.backbones, models):
        o = overall[m]
        L.append(f"| {m} | {o['rmse']:.4f} | {o['d_rmse']:+.4f} [{o['d_rmse_ci'][0]:+.4f}, {o['d_rmse_ci'][1]:+.4f}] | "
                 f"{o['d_mae']:+.4f} [{o['d_mae_ci'][0]:+.4f}, {o['d_mae_ci'][1]:+.4f}] | "
                 f"{fstats[b]['mean_l2_norm']:.2f} | {fstats[b]['mean_per_dim_std']:.3f} |")
    L.append(f"| constant | {overall['constant']['rmse']:.4f} | — | — | | |")
    L += ['', '## Per surface: RMSE − constant [95% CI]; mean prediction', '',
          '| surface | n | mean Mz | ' + ' | '.join(models) + ' |', '|---|---|---|' + '---|' * len(models)]
    for surf, res in per_surface.items():
        L.append(f"| {surf} | {res['constant']['n']} | {res['constant']['mean_target']:.3f} | " + ' | '.join(
            f"{res[m]['d_rmse']:+.3f} [{res[m]['d_rmse_ci'][0]:+.3f}, {res[m]['d_rmse_ci'][1]:+.3f}]; pred {res[m]['mean_pred']:.3f}"
            for m in models) + ' |')
    (a.out / 'PROBE.md').write_text('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    raise SystemExit(main())

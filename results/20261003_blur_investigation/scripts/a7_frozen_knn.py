"""H8 (c) on CPU: frozen ImageNet ResNet18 (the E3 initialisation) features of the canonical patches under different
blurs (the E3 vertical blur; the same sigma horizontally; isotropic), same preprocessing as paper_protocol_cv
(stored 64 px -> blur -> antialiased bilinear 256 px -> ImageNet norm), global-average-pooled 512-d, L2-normalised.
1) retrieval: rank of the same-run adjacent sample (<= 0.5 m) among all other samples by cosine similarity
2) cosine kNN regression (k = 5) with the E3 training folds:
     'E3 folds'          candidates = the fold's training samples (as the CNN sees them)
     'no same-run'       candidates = the fold's training samples of OTHER runs only (removes the near-duplicate leak)
   RMSE − RMSE(no blur) with a cluster bootstrap by run (2000).
Frozen features + kNN is NOT the fine-tuned network: this is a mechanism probe, not a re-run of E3."""
import json, sys
from pathlib import Path
import numpy as np
import torch
import torch.nn.functional as F
import torchvision
from PIL import Image
ROOT = Path('/home/holetown/resource_aware_exploration')
sys.path.insert(0, str(ROOT / 'scripts'))
from paper_protocol_cv import blur_vertical, to_model_input  # read-only reuse of the E3 code
torch.set_num_threads(32)
E3 = ROOT / 'results/20261002_paper_completion/e3_blur'
DS = {'regionA_p15': ROOT / 'datasets/20261002_paper_regA_pair_drone_all',
      'regionA_p15_tiltreg': ROOT / 'datasets/20261002_paper_regA_pair_drone_all_tiltreg'}
SIG = {'d3': 0.8125, 'd5': 2.1036, 'd8': 5.1700}
COND = [('none', None, 0)] + [(f'vert_{k}', 'v', s) for k, s in SIG.items()] + \
       [(f'horiz_{k}', 'h', s) for k, s in SIG.items()] + [('iso_d5', 'vh', SIG['d5'])]
def blur(t, ax, s):
    if ax is None: return t
    if 'v' in ax: t = blur_vertical(t, s)
    if 'h' in ax: t = blur_vertical(t.transpose(1, 2), s).transpose(1, 2)
    return t
net = torchvision.models.resnet18()
net.load_state_dict(torch.load(ROOT / 'models/pretrained/resnet18_imagenet1k_v1.pth', map_location='cpu'))
net.fc = torch.nn.Identity(); net.eval()
rng = np.random.default_rng(4)
out = {}
for ds, dsdir in DS.items():
    smp = json.loads((dsdir / 'dataset/dataset.json').read_text())['samples']
    pids = [s['patch_id'] for s in smp]; tgt = np.array([s['Mz'] for s in smp]); run = np.array([s['run_id'] for s in smp])
    xy = np.array([s['xy_yaw'][:2] for s in smp])
    D = np.hypot(xy[:, None, 0] - xy[None, :, 0], xy[:, None, 1] - xy[None, :, 1])
    adj = (run[:, None] == run[None, :]) & (D <= 0.5) & (D > 0)
    folds = json.loads((E3 / ds / 'd00/folds.json').read_text())
    fold_of = np.array([next(i for i, f in enumerate(folds) if p in set(f['test_keys'])) for p in pids])
    intrain = np.array([[p in set(f['train_keys']) for p in pids] for f in folds])
    raw = torch.stack([torch.from_numpy(np.asarray(Image.open(dsdir / 'dataset' / s['image']).convert('RGB'), dtype=np.float32).transpose(2, 0, 1) / 255) for s in smp])
    runs = sorted(set(run)); idx = {u: np.where(run == u)[0] for u in runs}
    boots = [np.concatenate([idx[u] for u in rng.choice(runs, len(runs))]) for _ in range(2000)]
    rm = lambda p, b: np.sqrt(np.mean((p[b] - tgt[b]) ** 2))
    R, preds = {}, {}
    print(f'=== {ds}: {len(smp)} samples')
    for name, ax, s in COND:
        x = torch.stack([blur(t, ax, s) for t in raw])
        with torch.no_grad():
            f = torch.cat([net(to_model_input(x[i:i + 128], 256)) for i in range(0, len(x), 128)]).numpy()
        f = f / np.linalg.norm(f, axis=1, keepdims=True); C = f @ f.T; np.fill_diagonal(C, -np.inf)
        # retrieval: percentile rank of the best adjacent sample
        ranks, top1 = [], []
        for i in range(len(pids)):
            if not adj[i].any(): continue
            best_adj = C[i][adj[i]].max()
            ranks.append(np.mean(C[i][np.isfinite(C[i])] > best_adj)); top1.append(adj[i][np.argmax(C[i])])
        r = {'adjacent_rank_frac_mean': float(np.mean(ranks)), 'nn_is_adjacent': float(np.mean(top1))}
        for regime in ['E3 folds', 'no same-run']:
            p = np.empty(len(pids))
            for i in range(len(pids)):
                cand = intrain[fold_of[i]].copy()
                if regime == 'no same-run': cand &= run != run[i]
                ci = np.where(cand)[0]; nn = ci[np.argsort(-C[i, ci])[:5]]
                p[i] = tgt[nn].mean()
            preds[(name, regime)] = p
            r[regime] = {'rmse': float(rm(p, np.arange(len(p))))}
        R[name] = r
    for name, _, _ in COND:
        for regime in ['E3 folds', 'no same-run']:
            p, p0 = preds[(name, regime)], preds[('none', regime)]
            d = np.array([rm(p, b) - rm(p0, b) for b in boots])
            R[name][regime]['minus_none'] = float(rm(p, np.arange(len(p))) - rm(p0, np.arange(len(p))))
            R[name][regime]['minus_none_ci'] = np.percentile(d, [2.5, 97.5]).tolist()
        e, n = R[name]['E3 folds'], R[name]['no same-run']
        print(f'{name:10s} retrieval: adjacent beaten by {R[name]["adjacent_rank_frac_mean"]*100:5.2f} % of samples, top-1 is adjacent {R[name]["nn_is_adjacent"]*100:5.1f} % | '
              f'kNN E3 folds {e["rmse"]:.4f} Δ {e["minus_none"]:+.4f} [{e["minus_none_ci"][0]:+.4f}, {e["minus_none_ci"][1]:+.4f}] | '
              f'no same-run {n["rmse"]:.4f} Δ {n["minus_none"]:+.4f} [{n["minus_none_ci"][0]:+.4f}, {n["minus_none_ci"][1]:+.4f}]')
    out[ds] = R
Path(sys.argv[1]).write_text(json.dumps(out, indent=1))

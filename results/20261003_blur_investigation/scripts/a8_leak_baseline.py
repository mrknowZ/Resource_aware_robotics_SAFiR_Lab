"""No-image 'label autocorrelation' baseline on the E3 folds (protocol P, 5-fold by patch_id):
predict a test sample by the mean Mz of the fold's TRAINING samples of the SAME RUN within 0.5 m (adjacent along-track
samples); fallback (no such neighbour) = fold training mean. Compared with ResNet d0 / d5 (seed ensembles) and the
constant; cluster bootstrap by run (5000). CPU, read-only."""
import json, sys
from pathlib import Path
import numpy as np
ROOT = Path('/home/holetown/resource_aware_exploration')
sys.path.insert(0, str(ROOT / 'scripts'))
from bootstrap_eval import collect
E3 = ROOT / 'results/20261002_paper_completion/e3_blur'
DS = {'regionA_p15': ROOT / 'datasets/20261002_paper_regA_pair_drone_all',
      'regionA_p15_tiltreg': ROOT / 'datasets/20261002_paper_regA_pair_drone_all_tiltreg'}
rng = np.random.default_rng(5); out = {}
for ds, dsdir in DS.items():
    smp = {s['patch_id']: s for s in json.loads((dsdir / 'dataset/dataset.json').read_text())['samples']}
    res = {d: collect(E3 / ds / f'd{d:02d}') for d in [0, 5]}
    pids = sorted(res[0]); tgt = np.array([res[0][p]['target'] for p in pids]); run = np.array([smp[p]['run_id'] for p in pids])
    xy = np.array([smp[p]['xy_yaw'][:2] for p in pids]); const = np.array([res[0][p]['constant'] for p in pids])
    folds = json.loads((E3 / ds / 'd00/folds.json').read_text())
    fold_of = np.array([next(i for i, f in enumerate(folds) if p in set(f['test_keys'])) for p in pids])
    intrain = np.array([[p in set(f['train_keys']) for p in pids] for f in folds])
    D = np.hypot(xy[:, None, 0] - xy[None, :, 0], xy[:, None, 1] - xy[None, :, 1])
    leak = const.copy(); has = np.zeros(len(pids), bool)
    for i in range(len(pids)):
        m = intrain[fold_of[i]] & (run == run[i]) & (D[i] <= 0.5) & (D[i] > 0)
        if m.any(): leak[i] = tgt[m].mean(); has[i] = True
    P = {'constant': const, 'leak baseline (no image)': leak, 'resnet18 d0': np.array([res[0][p]['resnet18'] for p in pids]),
         'resnet18 d5': np.array([res[5][p]['resnet18'] for p in pids])}
    runs = sorted(set(run)); idx = {u: np.where(run == u)[0] for u in runs}
    boots = [np.concatenate([idx[u] for u in rng.choice(runs, len(runs))]) for _ in range(5000)]
    rm = lambda p, b: np.sqrt(np.mean((p[b] - tgt[b]) ** 2)); allb = np.arange(len(pids))
    R = {'coverage': float(has.mean())}
    print(f'=== {ds}: leak available for {has.mean()*100:.0f} % of test samples')
    for k, p in P.items():
        dl = np.array([rm(p, b) - rm(leak, b) for b in boots])
        R[k] = {'rmse': float(rm(p, allb)), 'rmse_ci': np.percentile([rm(p, b) for b in boots], [2.5, 97.5]).tolist(),
                'minus_leak': float(rm(p, allb) - rm(leak, allb)), 'minus_leak_ci': np.percentile(dl, [2.5, 97.5]).tolist()}
        print(f'  {k:28s} RMSE {R[k]["rmse"]:.4f} [{R[k]["rmse_ci"][0]:.4f}, {R[k]["rmse_ci"][1]:.4f}]  − leak baseline {R[k]["minus_leak"]:+.4f} [{R[k]["minus_leak_ci"][0]:+.4f}, {R[k]["minus_leak_ci"][1]:+.4f}]')
    out[ds] = R
Path(sys.argv[1]).write_text(json.dumps(out, indent=1))

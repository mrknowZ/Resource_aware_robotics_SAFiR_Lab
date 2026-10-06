"""Is within-surface Mz a property of the ground position (repeatable across runs)? Position baseline on E3 folds.
position baseline (no image): mean Mz of the fold TRAINING samples OF THE SAME TRACK (seed0 or permuted held-out; they overlap in xy) whose centre lies within R m of the test sample
(fallback: training mean). Cross-run repeatability: for each sample, Mz of the nearest sample of ANOTHER run within
0.3 m; within-surface Spearman. CPU, read-only. Cluster bootstrap by run (5000)."""
import json, sys
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr
ROOT = Path('/home/holetown/resource_aware_exploration')
sys.path.insert(0, str(ROOT / 'scripts'))
from bootstrap_eval import collect
E3 = ROOT / 'results/20261002_paper_completion/e3_blur'
DS = {'regionA_p15': ROOT / 'datasets/20261002_paper_regA_pair_drone_all',
      'regionA_p15_tiltreg': ROOT / 'datasets/20261002_paper_regA_pair_drone_all_tiltreg'}
SURF = ['smooth', 'fine_gravel', 'coarse_rock', 'boundary']
rng = np.random.default_rng(2)
out = {}
for ds, dsdir in DS.items():
    lab = json.loads((dsdir / 'surface_labels.json').read_text())['labels']
    smp = {s['patch_id']: s for s in json.loads((dsdir / 'dataset/dataset.json').read_text())['samples']}
    res = {d: collect(E3 / ds / f'd{d:02d}') for d in [0, 5]}
    pids = sorted(res[0]); tgt = np.array([res[0][p]['target'] for p in pids])
    run = np.array([smp[p]['run_id'] for p in pids]); S = np.array([lab[p]['surface'] for p in pids])
    track = np.array(['heldout' if 'heldout' in smp[p]['source_dataset'] else 'seed0' for p in pids])
    xy = np.array([smp[p]['xy_yaw'][:2] for p in pids])
    folds = json.loads((E3 / ds / 'd00/folds.json').read_text())
    fold_of = np.array([next(i for i, f in enumerate(folds) if p in set(f['test_keys'])) for p in pids])
    trainset = [set(f['train_keys']) for f in folds]
    intrain = np.array([[p in trainset[f] for p in pids] for f in range(len(folds))])
    D = np.hypot(xy[:, None, 0] - xy[None, :, 0], xy[:, None, 1] - xy[None, :, 1])
    print(f'=== {ds}: track extents seed0 {xy[track=="seed0"].min(0).round(1)}..{xy[track=="seed0"].max(0).round(1)}, '
          f'heldout {xy[track=="heldout"].min(0).round(1)}..{xy[track=="heldout"].max(0).round(1)}; '
          f'min distance seed0<->heldout {D[np.ix_(track=="seed0", track=="heldout")].min():.2f} m')
    # cross-run repeatability
    nn_other = np.full(len(pids), np.nan)
    for i in range(len(pids)):
        m = (run != run[i]) & (track == track[i]) & (D[i] <= 0.3)
        if m.any():
            nn_other[i] = tgt[np.where(m)[0][np.argmin(D[i][m])]]
    rep = {}
    for s in SURF:
        m = (S == s) & np.isfinite(nn_other)
        rep[s] = {'n': int(m.sum()), 'spearman_same_spot_other_run': float(spearmanr(tgt[m], nn_other[m])[0])}
    print('  cross-run repeatability (within surface, Mz here vs Mz of another run within 0.3 m):', {s: (v['n'], round(v['spearman_same_spot_other_run'], 2)) for s, v in rep.items()})
    runs = sorted(set(run)); idx = {u: np.where(run == u)[0] for u in runs}
    boots = [np.concatenate([idx[u] for u in rng.choice(runs, len(runs))]) for _ in range(5000)]
    rm = lambda p, b: np.sqrt(np.mean((p[b] - tgt[b]) ** 2)); allb = np.arange(len(pids))
    p0 = np.array([res[0][p]['resnet18'] for p in pids]); p5 = np.array([res[5][p]['resnet18'] for p in pids])
    const = np.array([res[0][p]['constant'] for p in pids])
    R = {'repeatability': rep, 'position_baseline': {}}
    for Rm in [0.15, 0.3, 0.5, 1.0]:
        pos = np.empty(len(pids))
        for i in range(len(pids)):
            m = intrain[fold_of[i]] & (track == track[i]) & (D[i] <= Rm)
            pos[i] = tgt[m].mean() if m.any() else tgt[intrain[fold_of[i]]].mean()
        r = {'rmse': float(rm(pos, allb)),
             'minus_constant_ci': np.percentile([rm(pos, b) - rm(const, b) for b in boots], [2.5, 97.5]).tolist(),
             'resnet_d0_minus_pos': float(rm(p0, allb) - rm(pos, allb)),
             'resnet_d0_minus_pos_ci': np.percentile([rm(p0, b) - rm(pos, b) for b in boots], [2.5, 97.5]).tolist(),
             'resnet_d5_minus_pos': float(rm(p5, allb) - rm(pos, allb)),
             'within_surface_rho': {s: float(spearmanr(pos[S == s], tgt[S == s])[0]) for s in SURF}}
        R['position_baseline'][Rm] = r
        print(f'  position baseline R={Rm} m: RMSE {r["rmse"]:.4f} (const {rm(const, allb):.4f}); ResNet d0 − pos {r["resnet_d0_minus_pos"]:+.4f} '
              f'[{r["resnet_d0_minus_pos_ci"][0]:+.4f}, {r["resnet_d0_minus_pos_ci"][1]:+.4f}]; d5 − pos {r["resnet_d5_minus_pos"]:+.4f}; '
              f'within-surface rho {({s: round(x, 2) for s, x in r["within_surface_rho"].items()})}')
    out[ds] = R
Path(sys.argv[1]).write_text(json.dumps(out, indent=1))

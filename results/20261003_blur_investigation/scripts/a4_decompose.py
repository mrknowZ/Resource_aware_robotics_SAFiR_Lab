"""Is the blur gain in telling surfaces apart (between-surface) or in ranking within a surface? CPU, existing predictions.
Surface-type oracle = per-fold training mean Mz of the test sample's surface label (5 strip types incl. boundary),
same folds as E3 (patch_id 5-fold). Cluster bootstrap by run (5000)."""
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
out = {}
rng = np.random.default_rng(1)
for ds, dsdir in DS.items():
    lab = json.loads((dsdir / 'surface_labels.json').read_text())['labels']
    res = {}
    for d in [0, 3, 5, 8]:
        wd = E3 / ds / f'd{d:02d}'
        cm = {s['patch_id']: s['run_id'] for s in json.loads((wd / 'cluster_map.json').read_text())['samples']}
        res[d] = collect(wd, cm)
    pids = sorted(res[0]); tgt = np.array([res[0][p]['target'] for p in pids]); run = np.array([res[0][p]['run'] for p in pids])
    S = np.array([lab[p]['surface'] for p in pids])
    folds = json.loads((E3 / ds / 'd00/folds.json').read_text())
    fold_of = {k: i for i, f in enumerate(folds) for k in f['test_keys']}
    train_of = [set(f['train_keys']) for f in folds]
    orc = np.zeros(len(pids))
    for i, p in enumerate(pids):
        tr = train_of[fold_of[p]]
        orc[i] = np.mean([lab[q]['Mz'] for q in tr if lab[q]['surface'] == S[i]])
    runs = sorted(set(run)); idx = {u: np.where(run == u)[0] for u in runs}
    boots = [np.concatenate([idx[u] for u in rng.choice(runs, len(runs))]) for _ in range(5000)]
    rm = lambda p, b: np.sqrt(np.mean((p[b] - tgt[b]) ** 2))
    allb = np.arange(len(pids))
    def stats(pred):
        smean = {s: pred[S == s].mean() for s in SURF}
        between = np.array([smean[s] for s in S])           # prediction replaced by its surface mean
        within = pred - between                             # within-surface deviation
        tmean = {s: tgt[S == s].mean() for s in SURF}
        return {'rmse': float(rm(pred, allb)),
                'rmse_if_pred_replaced_by_its_surface_mean': float(rm(between, allb)),
                'within_surface_spearman': {s: float(spearmanr(pred[S == s], tgt[S == s])[0]) for s in SURF},
                'within_surface_pred_sd': {s: float(pred[S == s].std()) for s in SURF},
                'surface_mean_pred_minus_target': {s: float(smean[s] - tmean[s]) for s in SURF}}
    R = {'oracle': stats(orc)}
    R['oracle']['rmse_ci'] = np.percentile([rm(orc, b) for b in boots], [2.5, 97.5]).tolist()
    for d in res:
        pred = np.array([res[d][p]['resnet18'] for p in pids]); R[f'd{d}'] = stats(pred)
        R[f'd{d}']['minus_oracle'] = float(rm(pred, allb) - rm(orc, allb))
        R[f'd{d}']['minus_oracle_ci'] = np.percentile([rm(pred, b) - rm(orc, b) for b in boots], [2.5, 97.5]).tolist()
    tv = tgt.var(); wv = np.mean([(tgt[S == s] - tgt[S == s].mean()) ** 2 for s in SURF for _ in [0]] and
                                np.concatenate([(tgt[S == s] - tgt[S == s].mean()) ** 2 for s in SURF]))
    R['label_within_surface_variance_share'] = float(wv / tv)
    out[ds] = R
    print(f'=== {ds}: label variance within surface type = {wv / tv:.2f} of total')
    for k, v in R.items():
        if not isinstance(v, dict): continue
        extra = f' minus oracle {v["minus_oracle"]:+.4f} [{v["minus_oracle_ci"][0]:+.4f}, {v["minus_oracle_ci"][1]:+.4f}]' if 'minus_oracle' in v else f' CI {v["rmse_ci"]}'
        print(f'{k:7s} RMSE {v["rmse"]:.4f}{extra} | surface-mean-only RMSE {v["rmse_if_pred_replaced_by_its_surface_mean"]:.4f}')
        print('        within-surface rho', {s: round(x, 2) for s, x in v['within_surface_spearman'].items()},
              '| pred sd', {s: round(x, 3) for s, x in v['within_surface_pred_sd'].items()},
              '| mean bias', {s: round(x, 3) for s, x in v['surface_mean_pred_minus_target'].items()})
Path(sys.argv[1]).write_text(json.dumps(out, indent=1))

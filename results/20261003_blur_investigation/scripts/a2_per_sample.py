"""H7 per-surface / error-direction breakdown and H5 neighbour-in-train breakdown of the blur gain (existing E3 predictions).
Seed-ensemble predictions (mean over seeds 0-2, as bootstrap_eval.collect). Cluster bootstrap by run (5000)."""
import json, sys
from pathlib import Path
import numpy as np
ROOT = Path('/home/holetown/resource_aware_exploration')
sys.path.insert(0, str(ROOT / 'scripts'))
from bootstrap_eval import collect
E3 = ROOT / 'results/20261002_paper_completion/e3_blur'
DS = {'regionA_p15': ROOT / 'datasets/20261002_paper_regA_pair_drone_all',
      'regionA_p15_tiltreg': ROOT / 'datasets/20261002_paper_regA_pair_drone_all_tiltreg'}
BLUR = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else [3, 4, 5, 6, 7, 8]
rng = np.random.default_rng(0)
report = {}
for ds, dsdir in DS.items():
    data = json.loads((dsdir / 'dataset/dataset.json').read_text())['samples']
    surf = {k: v['surface'] for k, v in json.loads((dsdir / 'surface_labels.json').read_text())['labels'].items()}
    meta = {s['patch_id']: s for s in data}
    res = {}
    for d in sorted(set([0, 5] + BLUR)):
        wd = E3 / ds / f'd{d:02d}'
        cm = {s['patch_id']: s['run_id'] for s in json.loads((wd / 'cluster_map.json').read_text())['samples']}
        res[d] = collect(wd, cm)
    folds = json.loads((E3 / ds / 'd00/folds.json').read_text())
    fold_of = {k: i for i, f in enumerate(folds) for k in f['test_keys']}
    pids = sorted(res[0])
    tgt = np.array([res[0][p]['target'] for p in pids]); run = np.array([res[0][p]['run'] for p in pids])
    p0 = np.array([res[0][p]['resnet18'] for p in pids])
    pb = np.mean([[res[d][p]['resnet18'] for p in pids] for d in BLUR], axis=0)  # mean over d=3..8 (each an ensemble)
    p5 = np.array([res[5][p]['resnet18'] for p in pids])
    S = np.array([surf.get(p, '?') for p in pids])
    src = np.array(['heldout' if 'heldout' in meta[p]['source_dataset'] else 'seed0' for p in pids])
    # H5: neighbours = same run, centre distance <= 0.45 m (spacing 0.3 m); fraction of neighbours in a different fold
    xy = np.array([meta[p]['xy_yaw'][:2] for p in pids]); fo = np.array([fold_of[p] for p in pids])
    nb_train_frac, near_train = [], []
    for i in range(len(pids)):
        dd = np.hypot(*(xy - xy[i]).T)
        same = (run == run[i]) & (dd <= 0.45) & (dd > 0)
        nb_train_frac.append(np.mean(fo[same] != fo[i]) if same.any() else np.nan)
        other = fo != fo[i]
        near_train.append(dd[other].min())
    nb_train_frac = np.array(nb_train_frac); near_train = np.array(near_train)
    runs = sorted(set(run)); idx = {u: np.where(run == u)[0] for u in runs}
    boots = [np.concatenate([idx[u] for u in rng.choice(runs, len(runs))]) for _ in range(5000)]
    def rm(p, m): return float(np.sqrt(np.mean((p[m] - tgt[m]) ** 2)))
    def delta(mask, pb_=pb):
        pt = rm(pb_, mask) - rm(p0, mask)
        bs = []
        for b in boots:
            bm = b[mask[b]]
            if len(bm) > 5:
                bs.append(np.sqrt(np.mean((pb_[bm] - tgt[bm]) ** 2)) - np.sqrt(np.mean((p0[bm] - tgt[bm]) ** 2)))
        return {'n': int(mask.sum()), 'rmse_d0': rm(p0, mask), 'rmse_blur': rm(pb_, mask), 'delta': pt,
                'ci': np.percentile(bs, [2.5, 97.5]).tolist()}
    R = {}
    allm = np.ones(len(pids), bool)
    R[f'all (blur=mean of d{BLUR})'] = delta(allm); R['all (d5)'] = delta(allm, p5)
    for s in ['smooth', 'fine_gravel', 'coarse_rock', 'boundary']:
        R[f'surface={s}'] = delta(S == s)
    for s in ['seed0', 'heldout']:
        R[f'track={s}'] = delta(src == s)
    R['neighbours all in train (frac=1)'] = delta(nb_train_frac == 1)
    R['some neighbour in test (frac<1)'] = delta(nb_train_frac < 1)
    q = np.quantile(near_train, [0.5])[0]
    R[f'nearest train centre <= median ({q:.3f} m)'] = delta(near_train <= q)
    R[f'nearest train centre > median'] = delta(near_train > q)
    # error direction
    e0 = p0 - tgt; eb = pb - tgt
    R['d0 over-predicts (e0>0)'] = delta(e0 > 0); R['d0 under-predicts (e0<0)'] = delta(e0 < 0)
    # decomposition: bias & spread per surface
    dec = {}
    for s in ['smooth', 'fine_gravel', 'coarse_rock', 'boundary']:
        m = S == s
        dec[s] = {'mean_target': float(tgt[m].mean()), 'bias_d0': float(e0[m].mean()), 'bias_blur': float(eb[m].mean()),
                  'sd_err_d0': float(e0[m].std()), 'sd_err_blur': float(eb[m].std())}
    # where does the squared-error reduction come from (share of total SSE change)
    dsse = (eb ** 2 - e0 ** 2)
    share = {s: float(dsse[S == s].sum() / dsse.sum()) for s in ['smooth', 'fine_gravel', 'coarse_rock', 'boundary']}
    report[ds] = {'breakdown': R, 'bias_decomposition': dec, 'share_of_SSE_change': share,
                  'nb_frac_dist': {'eq1': int(np.sum(nb_train_frac == 1)), 'lt1': int(np.sum(nb_train_frac < 1)), 'nan': int(np.isnan(nb_train_frac).sum())},
                  'near_train_m': np.percentile(near_train, [5, 50, 95]).tolist()}
    print(f'=== {ds}  (n={len(pids)}, runs={len(runs)}); nearest-train-centre p5/50/95 = {report[ds]["near_train_m"]}')
    for k, v in R.items():
        print(f'{k:45s} n={v["n"]:4d}  d0 {v["rmse_d0"]:.4f}  blur {v["rmse_blur"]:.4f}  Δ {v["delta"]:+.4f} [{v["ci"][0]:+.4f}, {v["ci"][1]:+.4f}]')
    for s, v in dec.items():
        print(f'  {s:12s} target {v["mean_target"]:.3f}  bias d0 {v["bias_d0"]:+.3f} blur {v["bias_blur"]:+.3f}  sd(err) d0 {v["sd_err_d0"]:.3f} blur {v["sd_err_blur"]:.3f}')
    print('  share of SSE change:', {k: round(v, 3) for k, v in share.items()}, report[ds]['nb_frac_dist'])
Path(sys.argv[1]).write_text(json.dumps(report, indent=1))

"""H8 (a), (b): does blur move predictions towards the label of same-run TRAINING neighbours (the leak) or towards the
cross-run place signal? CPU, existing predictions (seed ensembles), E3 folds.
leak  = mean Mz of the fold's training samples of the SAME RUN within LEAK_R = 0.5 m (the adjacent along-track samples)
place = mean Mz of the fold's training samples of OTHER runs on the same track within 0.5 m
OLS with surface fixed effects; cluster bootstrap by run for coefficients and for ΔRMSE subsets."""
import json, sys
from pathlib import Path
import numpy as np
ROOT = Path('/home/holetown/resource_aware_exploration')
sys.path.insert(0, str(ROOT / 'scripts'))
from bootstrap_eval import collect
E3 = ROOT / 'results/20261002_paper_completion/e3_blur'
DS = {'regionA_p15': ROOT / 'datasets/20261002_paper_regA_pair_drone_all',
      'regionA_p15_tiltreg': ROOT / 'datasets/20261002_paper_regA_pair_drone_all_tiltreg'}
LEAK_R = 0.5  # one along-track step (spacing 0.33-0.49 m, median 0.35); 0.35 m missed half of them
SURF = ['smooth', 'fine_gravel', 'coarse_rock', 'boundary']
rng = np.random.default_rng(3)
out = {}
for ds, dsdir in DS.items():
    lab = json.loads((dsdir / 'surface_labels.json').read_text())['labels']
    smp = {s['patch_id']: s for s in json.loads((dsdir / 'dataset/dataset.json').read_text())['samples']}
    res = {d: collect(E3 / ds / f'd{d:02d}') for d in [0, 3, 5, 8]}
    pids = sorted(res[0]); tgt = np.array([res[0][p]['target'] for p in pids])
    run = np.array([smp[p]['run_id'] for p in pids]); S = np.array([lab[p]['surface'] for p in pids])
    track = np.array(['heldout' if 'heldout' in smp[p]['source_dataset'] else 'seed0' for p in pids])
    xy = np.array([smp[p]['xy_yaw'][:2] for p in pids])
    folds = json.loads((E3 / ds / 'd00/folds.json').read_text())
    tk = [set(f['train_keys']) for f in folds]
    fold_of = np.array([next(i for i, f in enumerate(folds) if p in set(f['test_keys'])) for p in pids])
    intrain = np.array([[p in tk[f] for p in pids] for f in range(len(folds))])
    D = np.hypot(xy[:, None, 0] - xy[None, :, 0], xy[:, None, 1] - xy[None, :, 1])
    leak = np.full(len(pids), np.nan); place = np.full(len(pids), np.nan); nleak = np.zeros(len(pids), int)
    for i in range(len(pids)):
        tr = intrain[fold_of[i]]
        m = tr & (run == run[i]) & (D[i] <= LEAK_R) & (D[i] > 0)
        nleak[i] = m.sum()
        if m.any(): leak[i] = tgt[m].mean()
        m2 = tr & (run != run[i]) & (track == track[i]) & (D[i] <= 0.5)
        if m2.any(): place[i] = tgt[m2].mean()
    P = {d: np.array([res[d][p]['resnet18'] for p in pids]) for d in res}
    runs = sorted(set(run)); idx = {u: np.where(run == u)[0] for u in runs}
    boots = [np.concatenate([idx[u] for u in rng.choice(runs, len(runs))]) for _ in range(2000)]
    ok = np.isfinite(leak) & np.isfinite(place)
    def ols(y, cols, rows):
        X = np.column_stack([(S[rows] == s).astype(float) for s in SURF] + [c[rows] for c in cols])
        return np.linalg.lstsq(X, y[rows], rcond=None)[0][len(SURF):]
    R = {'n_with_leak_and_place': int(ok.sum()), 'n_leak_count': {int(k): int((nleak == k).sum()) for k in range(4)}}
    # (a) prediction = surface FE + b_leak*leak + b_place*place, per d
    print(f'=== {ds}: samples with leak & place {ok.sum()}; same-run training neighbours within {LEAK_R} m: {R["n_leak_count"]}')
    allok = np.where(ok)[0]
    for d in P:
        co = ols(P[d], [leak, place], allok)
        bs = np.array([ols(P[d], [leak, place], b[ok[b]]) for b in boots])
        R[f'coef_d{d}'] = {'leak': float(co[0]), 'place': float(co[1]), 'leak_ci': np.percentile(bs[:, 0], [2.5, 97.5]).tolist(),
                           'place_ci': np.percentile(bs[:, 1], [2.5, 97.5]).tolist()}
        print(f'  d{d}: pred ~ surface + {co[0]:.3f}·leak [{R[f"coef_d{d}"]["leak_ci"][0]:.3f}, {R[f"coef_d{d}"]["leak_ci"][1]:.3f}] '
              f'+ {co[1]:.3f}·place [{R[f"coef_d{d}"]["place_ci"][0]:.3f}, {R[f"coef_d{d}"]["place_ci"][1]:.3f}]')
    co_t = ols(tgt, [leak, place], allok); print(f'  target itself: {co_t[0]:.3f}·leak + {co_t[1]:.3f}·place')
    R['coef_target'] = co_t.tolist()
    # blur shift Δ = p5 − p0 vs (leak − p0) and (place − p0)
    for d in [3, 5, 8]:
        dl = P[d] - P[0]
        co = ols(dl, [leak - P[0], place - P[0]], allok)
        bs = np.array([ols(dl, [leak - P[0], place - P[0]], b[ok[b]]) for b in boots])
        R[f'shift_d{d}'] = {'towards_leak': float(co[0]), 'towards_leak_ci': np.percentile(bs[:, 0], [2.5, 97.5]).tolist(),
                            'towards_place': float(co[1]), 'towards_place_ci': np.percentile(bs[:, 1], [2.5, 97.5]).tolist()}
        print(f'  Δ(d{d} − d0) ~ surface + {co[0]:+.3f}·(leak − p0) [{R[f"shift_d{d}"]["towards_leak_ci"][0]:+.3f}, {R[f"shift_d{d}"]["towards_leak_ci"][1]:+.3f}] '
              f'{co[1]:+.3f}·(place − p0) [{R[f"shift_d{d}"]["towards_place_ci"][0]:+.3f}, {R[f"shift_d{d}"]["towards_place_ci"][1]:+.3f}]')
    # (b) gain by number of same-run training neighbours
    rm = lambda p, b: np.sqrt(np.mean((p[b] - tgt[b]) ** 2))
    for d in [3, 5, 8]:
        for name, m in [('0 same-run train neighbours', nleak == 0), ('1', nleak == 1), ('2+', nleak >= 2)]:
            ii = np.where(m)[0]
            bs = []
            for b in boots:
                bb = b[m[b]]
                if len(bb) > 3: bs.append(rm(P[d], bb) - rm(P[0], bb))
            r = {'n': int(m.sum()), 'rmse_d0': float(rm(P[0], ii)), 'delta': float(rm(P[d], ii) - rm(P[0], ii)), 'ci': np.percentile(bs, [2.5, 97.5]).tolist()}
            R[f'gain_d{d}_{name}'] = r
            print(f'  d{d} {name:28s} n={r["n"]:4d} RMSE d0 {r["rmse_d0"]:.4f}  Δ {r["delta"]:+.4f} [{r["ci"][0]:+.4f}, {r["ci"][1]:+.4f}]')
    out[ds] = R
Path(sys.argv[1]).write_text(json.dumps(out, indent=1))

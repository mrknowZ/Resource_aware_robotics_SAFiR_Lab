"""H8 (d) report for the Step 8 GPU runs: d5 − d0 under run-grouped folds and cross-track, with the E3 (patch_id folds)
gain beside it. Seed-ensemble predictions (bootstrap_eval.collect, cluster map = run), cluster bootstrap by run (5000),
paired across d. Also: constant, surface-type oracle on the same folds, per-seed RMSE, best epochs, within-surface rho."""
import json, sys
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr
ROOT = Path('/home/holetown/resource_aware_exploration')
sys.path.insert(0, str(ROOT / 'scripts'))
from bootstrap_eval import collect
G = ROOT / 'results/20261003_blur_investigation/gpu'
E3 = ROOT / 'results/20261002_paper_completion/e3_blur'
RUNS = {'G1 tilt, 5-fold by run': (G / 'G1_tilt_runfold', ROOT / 'datasets/20261002_paper_regA_pair_drone_all_tiltreg'),
        'G3 tilt, seed0 track -> held-out track': (G / 'G3_tilt_crosstrack', ROOT / 'datasets/20261002_paper_regA_pair_drone_all_tiltreg'),
        'G2 uncorr, 5-fold by run': (G / 'G2_uncorr_runfold', ROOT / 'datasets/20261002_paper_regA_pair_drone_all'),
        'E3 tilt, 5-fold by patch (reference)': (E3 / 'regionA_p15_tiltreg', ROOT / 'datasets/20261002_paper_regA_pair_drone_all_tiltreg'),
        'E3 uncorr, 5-fold by patch (reference)': (E3 / 'regionA_p15', ROOT / 'datasets/20261002_paper_regA_pair_drone_all')}
SURF = ['smooth', 'fine_gravel', 'coarse_rock', 'boundary']
rng = np.random.default_rng(7); out = {}; lines = []
for name, (root, dsdir) in RUNS.items():
    if not ((root / 'd00/summary.json').exists() and (root / 'd05/summary.json').exists()):
        print(f'{name}: incomplete, skipped'); continue
    lab = json.loads((dsdir / 'surface_labels.json').read_text())['labels']
    cm = {s['patch_id']: s['run_id'] for s in json.loads((root / 'd00/cluster_map.json').read_text())['samples']}
    res = {d: collect(root / f'd{d:02d}', cm) for d in [0, 5]}
    pids = sorted(res[0]); assert sorted(res[5]) == pids
    tgt = np.array([res[0][p]['target'] for p in pids]); run = np.array([res[0][p]['run'] for p in pids])
    S = np.array([lab[p]['surface'] for p in pids])
    p0 = np.array([res[0][p]['resnet18'] for p in pids]); p5 = np.array([res[5][p]['resnet18'] for p in pids])
    c = np.array([res[0][p]['constant'] for p in pids])
    folds = json.loads((root / 'd00/folds.json').read_text())
    gf = folds[0]['group_field']
    key = {p: (cm[p] if gf == 'run_id' else p) for p in pids}
    orc = np.empty(len(pids))
    for i, p in enumerate(pids):
        f = next(f for f in folds if key[p] in set(f['test_keys']))
        tr = set(f['train_keys'])
        orc[i] = np.mean([v['Mz'] for q, v in lab.items() if (cm.get(q) if gf == 'run_id' else q) in tr and v['surface'] == S[i]])
    runs = sorted(set(run)); idx = {u: np.where(run == u)[0] for u in runs}
    boots = [np.concatenate([idx[u] for u in rng.choice(runs, len(runs))]) for _ in range(5000)]
    rm = lambda p, b: float(np.sqrt(np.mean((p[b] - tgt[b]) ** 2))); A = np.arange(len(pids))
    ci = lambda f: np.percentile([f(b) for b in boots], [2.5, 97.5]).tolist()
    r = {'n': len(pids), 'n_runs': len(runs), 'group_field': gf,
         'rmse': {'constant': rm(c, A), 'oracle': rm(orc, A), 'd0': rm(p0, A), 'd5': rm(p5, A)},
         'd0_minus_constant': [rm(p0, A) - rm(c, A), ci(lambda b: rm(p0, b) - rm(c, b))],
         'd5_minus_constant': [rm(p5, A) - rm(c, A), ci(lambda b: rm(p5, b) - rm(c, b))],
         'd0_minus_oracle': [rm(p0, A) - rm(orc, A), ci(lambda b: rm(p0, b) - rm(orc, b))],
         'd5_minus_d0': [rm(p5, A) - rm(p0, A), ci(lambda b: rm(p5, b) - rm(p0, b))],
         'per_seed': {},
         'best_epoch_mean': {}, 'within_surface_rho': {}}
    for d in [0, 5]:
        r['per_seed'][d] = [x['rmse'] for x in json.loads((root / f'd{d:02d}/summary.json').read_text())['models']['resnet18']['per_seed']]
        r['best_epoch_mean'][d] = float(np.mean([json.loads(m.read_text())['best_epoch'] for m in (root / f'd{d:02d}').glob('fold_*/resnet18_s*_ev/metrics.json')]))
        pr = p0 if d == 0 else p5
        r['within_surface_rho'][d] = {s: float(spearmanr(pr[S == s], tgt[S == s])[0]) for s in SURF}
    out[name] = r
    f = lambda x: f'{x[0]:+.4f} [{x[1][0]:+.4f}, {x[1][1]:+.4f}]'
    lines += [f'| {name} | {r["n"]} / {r["n_runs"]} | {r["rmse"]["constant"]:.4f} | {r["rmse"]["oracle"]:.4f} | {r["rmse"]["d0"]:.4f} | '
              f'{r["rmse"]["d5"]:.4f} | {f(r["d0_minus_constant"])} | {f(r["d5_minus_d0"])} | '
              f'{" ".join(f"{x:.3f}" for x in r["per_seed"][0])} / {" ".join(f"{x:.3f}" for x in r["per_seed"][5])} | '
              f'{r["best_epoch_mean"][0]:.0f} / {r["best_epoch_mean"][5]:.0f} |']
    print(name, json.dumps({k: r[k] for k in ['within_surface_rho', 'd0_minus_oracle']}))
hdr = ['| split | n samples / runs | constant | surface oracle | ResNet d0 | ResNet d5 | d0 − constant [CI] | **d5 − d0 [CI]** | per-seed d0 / d5 | mean best epoch d0 / d5 |',
       '|---|---|---|---|---|---|---|---|---|---|']
txt = '\n'.join(hdr + lines) + '\n'
print(txt)
(G / 'H8d_REPORT.md').write_text('# H8 (d): blur gain without same-run neighbours in training\n\n' + txt)
(G / 'h8d_report.json').write_text(json.dumps(out, indent=1))

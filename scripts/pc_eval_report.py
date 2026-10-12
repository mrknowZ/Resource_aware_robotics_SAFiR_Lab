#!/usr/bin/env python3
"""Detailed tables for one finished evaluation directory (workstream E, 2026-09-26).

  pc_eval_report.py EVAL_DIR --dataset-name NAME [--folds FOLDS_JSON] [--registration JSON]

EVAL_DIR is a scripts/loro_cv.py or scripts/split_cv.py work directory (after
scripts/bootstrap_eval.py). Seed-averaged out-of-fold predictions are read with
bootstrap_eval.collect (clusters = the sample's own run_id from the dataset). Adds:

  * surface-type ORACLE on the same folds: predict each test sample by the mean Mz of
    its surface in the fold's TRAINING runs (same runs as the constant; LORO folds:
    all runs except the test run and loro_cv's validation run = next sorted run);
  * POSITION baseline on the same folds (added 2026-09-26, resumed E session): predict
    each test sample by the mean Mz of the fold's training samples whose patch centre
    lies within --position-radius-m (default 1 m) in NORTHING (along-track; any lane),
    fallback the constant. It reads no image and no surface label: it is what a model
    that only memorised "where on the track" would score. On the permuted held-out
    track (H6) it predicts the OLD surface at each position;
  * per-fold Spearman and RMSE of every model (fold = test run for LORO);
  * per-surface RMSE/MAE of every model vs the constant, with cluster-bootstrap CIs;
  * registration sensitivity: the same metrics restricted to samples whose source frame
    had a Husky-fiducial error <= --max-frame-err-m (scripts/pc_registration_check.py);
  * within-surface Spearman (does a model rank samples inside one strip?).

Writes EVAL_DIR/report.json and EVAL_DIR/REPORT.md. No training; no labels changed.
"""
if __package__:
    from .field.output_safety import guard_outputs, add_overwrite_argument
else:
    try:
        from field.output_safety import guard_outputs, add_overwrite_argument
    except ModuleNotFoundError:  # file-based test imports from the repository root
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument

import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location('bootstrap_eval', ROOT / 'scripts' / 'bootstrap_eval.py')
be = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(be)
MODEL_ORDER = ('oracle', 'position', 'resnet18', 'dinov2', 'dinov3', 'colour ridge')


def rmse(p, t):
    return float(np.sqrt(np.mean((np.asarray(p) - np.asarray(t)) ** 2)))


def mae(p, t):
    return float(np.mean(np.abs(np.asarray(p) - np.asarray(t))))


def boot_diff(rows, models, n_boot, seed=0):
    """Cluster-by-run bootstrap of (model - constant) RMSE/MAE. rows: list of dicts."""
    runs = sorted({r['run'] for r in rows})
    by = {u: [r for r in rows if r['run'] == u] for u in runs}
    rng = np.random.default_rng(seed)
    out = {m: {'d_rmse': [], 'd_mae': []} for m in models}
    for _ in range(n_boot):
        pick = rng.choice(runs, size=len(runs), replace=True)
        s = [r for u in pick for r in by[u]]
        t = np.array([r['target'] for r in s]); c = np.array([r['constant'] for r in s])
        for m in models:
            p = np.array([r[m] for r in s])
            out[m]['d_rmse'].append(rmse(p, t) - rmse(c, t))
            out[m]['d_mae'].append(mae(p, t) - mae(c, t))
    res = {}
    t = np.array([r['target'] for r in rows]); c = np.array([r['constant'] for r in rows])
    for m in models:
        p = np.array([r[m] for r in rows])
        res[m] = {'n': len(rows), 'n_runs': len(runs), 'rmse': rmse(p, t), 'mae': mae(p, t),
                  'd_rmse': rmse(p, t) - rmse(c, t), 'd_mae': mae(p, t) - mae(c, t),
                  'd_rmse_ci': [float(np.percentile(out[m]['d_rmse'], 2.5)), float(np.percentile(out[m]['d_rmse'], 97.5))],
                  'd_mae_ci': [float(np.percentile(out[m]['d_mae'], 2.5)), float(np.percentile(out[m]['d_mae'], 97.5))]}
    res['constant'] = {'n': len(rows), 'rmse': rmse(c, t), 'mae': mae(c, t)}
    return res


def boot_pairs(rows, pairs, n_boot, seed=1):
    """Cluster-by-run bootstrap of RMSE(m1) - RMSE(m2) for model pairs (paired: same resamples)."""
    runs = sorted({r['run'] for r in rows})
    by = {u: [r for r in rows if r['run'] == u] for u in runs}
    rng = np.random.default_rng(seed)
    d = {p: [] for p in pairs}
    for _ in range(n_boot):
        s = [r for u in rng.choice(runs, size=len(runs), replace=True) for r in by[u]]
        t = np.array([r['target'] for r in s])
        for m1, m2 in pairs:
            d[(m1, m2)].append(rmse([r[m1] for r in s], t) - rmse([r[m2] for r in s], t))
    t = [r['target'] for r in rows]
    return [{'m1': m1, 'm2': m2, 'd_rmse': rmse([r[m1] for r in rows], t) - rmse([r[m2] for r in rows], t),
             'd_rmse_ci': [float(np.percentile(d[(m1, m2)], 2.5)), float(np.percentile(d[(m1, m2)], 97.5))]}
            for m1, m2 in pairs]


def fold_train_runs(eval_dir):
    """fold dir -> set of TRAIN runs, from the fold's own dataset.json."""
    out = {}
    for fd in sorted(eval_dir.glob('fold_*')):
        d = json.loads((fd / 'dataset.json').read_text())
        out[fd.name] = ({s['run_id'] for s in d['samples'] if s['split'] == 'train'},
                        {s['patch_id'] for s in d['samples'] if s['split'] == 'test'})
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('eval_dir', type=Path)
    ap.add_argument('--dataset-name', required=True, help='datasets/<name> (with surface_labels.json)')
    ap.add_argument('--registration', type=Path, nargs='+',
                    help='one or more scripts/pc_registration_check.py outputs covering the samples')
    ap.add_argument('--max-frame-err-m', type=float, default=1.0)
    ap.add_argument('--n-boot', type=int, default=5000)
    ap.add_argument('--position-radius-m', type=float, default=1.0)
    ap.add_argument('--metric', default='Mz', choices=['Mz', 'Momega', 'Mp_sim'],
                    help='label the evaluation was trained on; oracle and position use the same label')
    add_overwrite_argument(ap)
    a = ap.parse_args()
    guard_outputs([a.eval_dir / 'report.json', a.eval_dir / 'REPORT.md'], overwrite=a.overwrite)

    ds_dir = ROOT / 'datasets' / a.dataset_name
    data = json.loads((ds_dir / 'dataset' / 'dataset.json').read_text())
    labels = json.loads((ds_dir / 'surface_labels.json').read_text())['labels']
    run_of = {s['patch_id']: s['run_id'] for s in data['samples']}
    mz = {s['patch_id']: s[a.metric] for s in data['samples']}   # the evaluated label (Mz by default)
    rows = be.collect(a.eval_dir, run_of)
    for pid, r in rows.items():
        if abs(r['target'] - mz[pid]) > 1e-6:
            raise SystemExit(f'target mismatch for {pid}')
        r['surface'] = labels[pid]['surface']
    # Oracle on the same folds, from the fold's training runs.
    for fname, (train_runs, test_ids) in fold_train_runs(a.eval_dir).items():
        tr = [pid for pid in labels if labels[pid]['run_id'] in train_runs and pid in mz]
        const = float(np.mean([mz[p] for p in tr]))
        means = {}
        for p in tr:
            means.setdefault(labels[p]['surface'], []).append(mz[p])
        means = {k: float(np.mean(v)) for k, v in means.items()}
        tr_n = np.array([labels[p]['n_m'] for p in tr]); tr_mz = np.array([mz[p] for p in tr])
        for pid in test_ids:
            if pid in rows:
                rows[pid]['oracle'] = means.get(rows[pid]['surface'], const)
                near = np.abs(tr_n - labels[pid]['n_m']) <= a.position_radius_m
                rows[pid]['position'] = float(tr_mz[near].mean()) if near.any() else const
                if abs(rows[pid]['constant'] - const) > 1e-6:
                    raise SystemExit(f'{fname}: constant from predictions ({rows[pid]["constant"]}) '
                                     f'!= training-run mean ({const}); folds disagree')
    allrows = list(rows.values())
    models = [m for m in MODEL_ORDER if all(m in r for r in allrows)]
    rep = {'eval_dir': str(a.eval_dir), 'dataset': a.dataset_name, 'metric': a.metric, 'n': len(allrows),
           'models': models, 'n_boot': a.n_boot, 'position_radius_m': a.position_radius_m}
    rep['overall'] = boot_diff(allrows, models, a.n_boot)
    img = [m for m in ('resnet18', 'dinov2', 'dinov3') if m in models]
    pairs = [(x, y) for i, x in enumerate(img) for y in img[i + 1:]] + [(m, 'oracle') for m in img]
    rep['pairwise'] = boot_pairs(allrows, pairs, a.n_boot) if img else []

    # Per fold (grouped by the fold's test runs).
    per_fold = []
    for fd in sorted(a.eval_dir.glob('fold_*'), key=lambda p: int(p.name.split('_')[1])):
        ids = fold_train_runs(a.eval_dir)[fd.name][1]
        rs = [rows[p] for p in ids if p in rows]
        t = [r['target'] for r in rs]
        row = {'fold': fd.name, 'n': len(rs), 'constant_rmse': rmse([r['constant'] for r in rs], t)}
        for m in models:
            p = [r[m] for r in rs]
            row[m] = {'spearman': be.spearman(np.array(p), np.array(t)), 'rmse': rmse(p, t)}
        per_fold.append(row)
    rep['per_fold'] = per_fold

    # Per surface.
    rep['per_surface'] = {}
    for surf in ('smooth', 'fine_gravel', 'coarse_rock', 'boundary'):
        rs = [r for r in allrows if r['surface'] == surf]
        if len(rs) >= 3 and len({r['run'] for r in rs}) >= 2:
            res = boot_diff(rs, models, a.n_boot)
            for m in models:
                res[m]['within_surface_spearman'] = be.spearman(np.array([r[m] for r in rs]),
                                                                np.array([r['target'] for r in rs]))
                res[m]['mean_pred'] = float(np.mean([r[m] for r in rs]))
            res['constant']['mean_target'] = float(np.mean([r['target'] for r in rs]))
            rep['per_surface'][surf] = res

    # Registration sensitivity.
    if a.registration:
        err, covered = {}, set()
        for path in a.registration:
            reg = json.loads(path.read_text())
            covered |= {s['patch_id'] for s in reg['samples']}
            err.update({s['patch_id']: s['frame_err_m'] for s in reg['samples'] if s['detected']})
        missing = set(rows) - covered
        if missing:
            raise SystemExit(f'{len(missing)} evaluated samples are not in any registration file')
        good = [r for pid, r in rows.items() if err.get(pid) is not None and err[pid] <= a.max_frame_err_m]
        rep['registration_subset'] = {'max_frame_err_m': a.max_frame_err_m, 'n_kept': len(good),
                                      'n_total': len(allrows), **boot_diff(good, models, a.n_boot)}

    def nan_to_none(o):   # e.g. within-surface rho of the oracle when one fold predicts one value
        if isinstance(o, float) and not np.isfinite(o):
            return None
        if isinstance(o, dict):
            return {k: nan_to_none(v) for k, v in o.items()}
        if isinstance(o, list):
            return [nan_to_none(v) for v in o]
        return o
    (a.eval_dir / 'report.json').write_text(json.dumps(nan_to_none(rep), indent=2, allow_nan=False))
    L = [f'# Report: {a.eval_dir.name} ({len(allrows)} samples, dataset {a.dataset_name})', '',
         f'Cluster bootstrap by run, {a.n_boot} resamples; model predictions averaged over seeds; oracle = '
         f'training-run mean {a.metric} of the sample\'s surface; position = training mean {a.metric} within '
         f'{a.position_radius_m} m northing (no image, no surface label).', '',
         '| Model | RMSE | RMSE − const [95% CI] | MAE − const [95% CI] |', '|---|---|---|---|']
    o = rep['overall']
    for m in models:
        L.append(f"| {m} | {o[m]['rmse']:.4f} | {o[m]['d_rmse']:+.4f} [{o[m]['d_rmse_ci'][0]:+.4f}, {o[m]['d_rmse_ci'][1]:+.4f}] | "
                 f"{o[m]['d_mae']:+.4f} [{o[m]['d_mae_ci'][0]:+.4f}, {o[m]['d_mae_ci'][1]:+.4f}] |")
    L.append(f"| constant | {o['constant']['rmse']:.4f} | — | — |")
    if rep['pairwise']:
        L += ['', '## Paired model differences: RMSE(m1) − RMSE(m2) [95% CI] (same cluster resamples)', '',
              '| m1 − m2 | ΔRMSE [95% CI] |', '|---|---|']
        for q in rep['pairwise']:
            L.append(f"| {q['m1']} − {q['m2']} | {q['d_rmse']:+.4f} [{q['d_rmse_ci'][0]:+.4f}, {q['d_rmse_ci'][1]:+.4f}] |")
    L += ['', '## Per fold: Spearman ρ (RMSE)', '', '| fold | n | ' + ' | '.join(models) + ' | const RMSE |',
          '|---|---|' + '---|' * (len(models) + 1)]
    for f in per_fold:
        L.append(f"| {f['fold']} | {f['n']} | " + ' | '.join(
            f"{f[m]['spearman']:+.2f} ({f[m]['rmse']:.3f})" for m in models) + f" | {f['constant_rmse']:.3f} |")
    L += ['', '## Per surface: RMSE − constant [95% CI]; mean prediction vs mean target; within-surface ρ', '',
          f'| surface | n | mean {a.metric} | ' + ' | '.join(models) + ' |', '|---|---|---|' + '---|' * len(models)]
    for surf, res in rep['per_surface'].items():
        L.append(f"| {surf} | {res['constant']['n']} | {res['constant']['mean_target']:.3f} | " + ' | '.join(
            f"{res[m]['d_rmse']:+.3f} [{res[m]['d_rmse_ci'][0]:+.3f}, {res[m]['d_rmse_ci'][1]:+.3f}]; "
            f"pred {res[m]['mean_pred']:.3f}; ρ {res[m]['within_surface_spearman']:+.2f}" for m in models) + ' |')
    if a.registration:
        g = rep['registration_subset']
        L += ['', f"## Registration subset: source-frame fiducial error <= {a.max_frame_err_m} m "
              f"({g['n_kept']} of {g['n_total']} samples)", '', '| Model | RMSE − const [95% CI] | MAE − const [95% CI] |', '|---|---|---|']
        for m in models:
            L.append(f"| {m} | {g[m]['d_rmse']:+.4f} [{g[m]['d_rmse_ci'][0]:+.4f}, {g[m]['d_rmse_ci'][1]:+.4f}] | "
                     f"{g[m]['d_mae']:+.4f} [{g[m]['d_mae_ci'][0]:+.4f}, {g[m]['d_mae_ci'][1]:+.4f}] |")
    (a.eval_dir / 'REPORT.md').write_text('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    raise SystemExit(main())

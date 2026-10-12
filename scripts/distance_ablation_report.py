#!/usr/bin/env python3
"""E2 (Fortin et al. Fig. 3): UGV (front-camera BEV) RMSE versus the patch's distance from the camera.

  distance_ablation_report.py --front EVAL_DIR --out DIR [--uav EVAL_DIR] [--field camera_distance_m]
                              [--bins 1 2 3 ... 10] [--n-boot 5000]

--front: a scripts/paper_protocol_cv.py work dir trained on the front patches with every view 1-10 m from the camera
(--views-field views --test-all-views): each fold's <model>_s<seed>_ev/views_predictions.json holds one prediction per
(test patch, view) with the view's camera distance. Seeds are averaged per (patch, view).
--uav: the drone-view paper-protocol run; its canonical out-of-fold predictions on the SAME patch ids give the
reference line (one RMSE, all distances).
Per distance bin [b, b+1) m and model: n views, n patches, RMSE [95 % CI], RMSE − constant [95 % CI],
RMSE − UAV RMSE on the same patches [95 % CI]. Cluster bootstrap by run (patch ids from cluster_map.json).
"""
if __package__:
    from .field.output_safety import guard_outputs, add_overwrite_argument
else:
    try:
        from field.output_safety import guard_outputs, add_overwrite_argument
    except ModuleNotFoundError:  # file-based test imports from the repository root
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bootstrap_eval import MODELS, collect  # noqa: E402


def load_views(eval_dir, field):
    """(patch_id, view) -> {'target','constant','dist','run', model: mean over seeds}."""
    rows, preds = {}, defaultdict(lambda: defaultdict(list))
    for fold in sorted(eval_dir.glob('fold_*')):
        for m in MODELS:
            for f in fold.glob(f'{m}_s*_ev/views_predictions.json'):
                for r in json.loads(f.read_text()):
                    k = (r['patch_id'], r['view'])
                    rows.setdefault(k, {'target': r['target'], 'constant': r['constant'], 'dist': r.get(field),
                                        'run': r['run_id']})
                    preds[k][m].append(r[m])
    for k, d in preds.items():
        for m, v in d.items():
            rows[k][m] = float(np.mean(v))
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--front', type=Path, required=True)
    ap.add_argument('--uav', type=Path, default=None)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--field', default='camera_distance_m')
    ap.add_argument('--bins', type=float, nargs='+', default=list(range(1, 11)))
    ap.add_argument('--n-boot', type=int, default=5000)
    ap.add_argument('--seed', type=int, default=0)
    add_overwrite_argument(ap)
    a = ap.parse_args()
    guard_outputs([a.out / 'distance_report.json', a.out / 'DISTANCE_REPORT.md'], overwrite=a.overwrite)
    V = load_views(a.front, a.field)
    if not V:
        sys.exit('no views_predictions.json found (run paper_protocol_cv.py with --test-all-views)')
    if any(r['dist'] is None for r in V.values()):
        sys.exit(f'some views have no {a.field}')
    models = [m for m in MODELS if all(m in r for r in V.values())]
    keys = sorted(V)
    pid = np.array([k[0] for k in keys]); run = np.array([V[k]['run'] for k in keys])
    dist = np.array([V[k]['dist'] for k in keys]); t = np.array([V[k]['target'] for k in keys])
    c = np.array([V[k]['constant'] for k in keys])
    U = None
    if a.uav:
        cm = {s['patch_id']: s['run_id'] for s in json.loads((a.uav / 'cluster_map.json').read_text())['samples']}
        U = collect(a.uav, cm)
    runs = sorted(set(run))
    idx = {u: np.where(run == u)[0] for u in runs}
    rng = np.random.default_rng(a.seed)
    boots = [rng.choice(runs, len(runs)) for _ in range(a.n_boot)]
    edges = list(a.bins)
    out = {'n_views': len(keys), 'n_patches': len(set(pid)), 'n_runs': len(runs), 'field': a.field,
           'distance_range': [float(dist.min()), float(dist.max())], 'models': {}}
    lines = [f'# Front-view RMSE by camera distance ({len(keys)} (patch, view) rows, {len(set(pid))} patches, '
             f'{len(runs)} runs; {a.n_boot} cluster-by-run resamples)', '']
    for m in models:
        p = np.array([V[k][m] for k in keys])
        ref = None
        if U is not None:
            shared = sorted(set(pid) & {q for q in U if m in U[q]})
            if shared:
                up = np.array([U[q][m] for q in shared]); ut = np.array([U[q]['target'] for q in shared])
                urun = np.array([U[q]['run'] for q in shared])
                ref = {'n_patches': len(shared), 'rmse': float(np.sqrt(np.mean((up - ut) ** 2))),
                       'pids': set(shared)}
                uidx = {u: np.where(urun == u)[0] for u in runs}
        rows = []
        for lo, hi in zip(edges[:-1], edges[1:]):
            sel = (dist >= lo) & (dist < hi)
            if sel.sum() < 2:
                continue
            r_ = float(np.sqrt(np.mean((p[sel] - t[sel]) ** 2)))
            rc = float(np.sqrt(np.mean((c[sel] - t[sel]) ** 2)))
            bs, bc, bu = [], [], []
            for pick in boots:
                ii = np.concatenate([idx[u] for u in pick]); ii = ii[sel[ii]]
                if len(ii) < 2:
                    continue
                e = float(np.sqrt(np.mean((p[ii] - t[ii]) ** 2)))
                bs.append(e); bc.append(e - float(np.sqrt(np.mean((c[ii] - t[ii]) ** 2))))
                if ref is not None:
                    jj = np.concatenate([uidx[u] for u in pick if u in uidx])
                    if len(jj):
                        bu.append(e - float(np.sqrt(np.mean((up[jj] - ut[jj]) ** 2))))
            row = {'bin_m': [lo, hi], 'n_views': int(sel.sum()), 'n_patches': int(len(set(pid[sel]))),
                   'rmse': r_, 'rmse_ci': np.percentile(bs, [2.5, 97.5]).tolist(), 'constant_rmse': rc,
                   'minus_constant': r_ - rc, 'minus_constant_ci': np.percentile(bc, [2.5, 97.5]).tolist()}
            if ref is not None and bu:
                row['minus_uav'] = r_ - ref['rmse']; row['minus_uav_ci'] = np.percentile(bu, [2.5, 97.5]).tolist()
            rows.append(row)
        out['models'][m] = {'bins': rows, 'uav_reference': ({k: v for k, v in ref.items() if k != 'pids'}
                                                            if ref else None)}
        lines += [f'## {m}' + (f' — UAV reference RMSE {ref["rmse"]:.4f} ({ref["n_patches"]} patches, canonical drone '
                               'view, same patches)' if ref else ''), '',
                  '| distance (m) | views | patches | RMSE [95 % CI] | RMSE − constant [95 % CI] | RMSE − UAV [95 % CI] |',
                  '|---|---|---|---|---|---|']
        for r in rows:
            mu = (f'{r["minus_uav"]:+.4f} [{r["minus_uav_ci"][0]:+.4f}, {r["minus_uav_ci"][1]:+.4f}]'
                  if 'minus_uav' in r else '—')
            lines.append(f'| {r["bin_m"][0]:g}–{r["bin_m"][1]:g} | {r["n_views"]} | {r["n_patches"]} | '
                         f'{r["rmse"]:.4f} [{r["rmse_ci"][0]:.4f}, {r["rmse_ci"][1]:.4f}] | '
                         f'{r["minus_constant"]:+.4f} [{r["minus_constant_ci"][0]:+.4f}, {r["minus_constant_ci"][1]:+.4f}] | {mu} |')
        lines.append('')
    lines.append('RMSE − UAV: the bin RMSE minus the drone model\'s RMSE on all shared patches (same run resample); the '
                 'UAV reference is not distance-binned (the drone sees every patch from ~20 m).')
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / 'distance_report.json').write_text(json.dumps(out, indent=1))
    (a.out / 'DISTANCE_REPORT.md').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()

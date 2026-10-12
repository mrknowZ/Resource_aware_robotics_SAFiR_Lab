#!/usr/bin/env python3
"""Fortin et al. Table I from paper_protocol_cv.py outputs: UAV (drone) vs UGV (front BEV) per metric, model and row.

  paper_table1.py --root DIR --metrics Mz Momega [Mp_sim] --out DIR
        [--surfaces surface_labels.json ...] [--location-field site_id] [--location-map JSON]
        [--uav drone] [--ugv front] [--n-boot 5000]

Expects DIR/<uav>_<metric>/ and DIR/<ugv>_<metric>/ (paper_protocol_cv.py work dirs on the same patch ids and labels).
Rows: each surface (from surface_labels.json 'labels' -> {'surface'}), each location (cluster_map.json field, or a
patch_id -> location JSON), and 'whole'. Per row and model (seeds averaged per sample):
  RMSE_UAV, RMSE_UGV, constant RMSE (training mean of each fold), RMSE − constant per view [95 % CI],
  RMSE_UGV − RMSE_UAV [95 % CI] and the paper's 100·(UGV − UAV)/UGV [95 % CI].
Cluster bootstrap by run (whole runs resampled; the two views share the resample, so the comparison is paired).
A model "works" in a row only if its RMSE − constant CI lies below 0 (plan §5). Refuses mismatched samples/targets.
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
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bootstrap_eval import MODELS, collect  # noqa: E402


def rmse(p, a):
    return float(np.sqrt(np.mean((p - a) ** 2)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--root', type=Path, required=True)
    ap.add_argument('--metrics', nargs='+', required=True)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--uav', default='drone')
    ap.add_argument('--ugv', default='front')
    ap.add_argument('--surfaces', type=Path, nargs='*', default=[])
    ap.add_argument('--location-field', default=None, help='cluster_map.json field for location rows (e.g. site_id)')
    ap.add_argument('--location-map', type=Path, default=None, help='JSON patch_id -> location (overrides field)')
    ap.add_argument('--n-boot', type=int, default=5000)
    ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--title', default='')
    add_overwrite_argument(ap)
    a = ap.parse_args()
    guard_outputs([a.out / 'table1.json', a.out / 'TABLE1.md'], overwrite=a.overwrite)

    surf = {}
    for f in a.surfaces:
        surf.update({k: v['surface'] for k, v in json.loads(f.read_text())['labels'].items()})
    out = {'n_boot': a.n_boot, 'metrics': {}}
    lines = [f'# Table I (paper protocol) {a.title}'.rstrip(), '',
             f'UAV = {a.uav}, UGV = {a.ugv}. Cluster bootstrap by run ({a.n_boot} resamples, paired across views). '
             'Δ = RMSE_UGV − RMSE_UAV (> 0: UAV better); paper figure = 100·Δ/RMSE_UGV. '
             '"works" = RMSE − constant CI below 0.', '']
    for metric in a.metrics:
        du, dg = a.root / f'{a.uav}_{metric}', a.root / f'{a.ugv}_{metric}'
        if not (du / 'summary.json').exists() or not (dg / 'summary.json').exists():
            print(f'skip {metric}: missing {du} or {dg}')
            continue
        cmap = {s['patch_id']: s for s in json.loads((du / 'cluster_map.json').read_text())['samples']}
        run_of = {k: v['run_id'] for k, v in cmap.items()}
        U, G = collect(du, run_of), collect(dg, run_of)
        if set(U) != set(G):
            sys.exit(f'{metric}: views differ in samples ({len(set(U) ^ set(G))})')
        pids = sorted(U)
        if any(abs(U[p]['target'] - G[p]['target']) > 1e-9 for p in pids):
            sys.exit(f'{metric}: targets differ between views')
        loc = {}
        if a.location_map:
            loc = json.loads(a.location_map.read_text())
        elif a.location_field:
            loc = {p: str(cmap[p].get(a.location_field)) for p in pids}
        groups = {}
        if surf:
            missing = [p for p in pids if p not in surf]
            if missing:
                sys.exit(f'{metric}: {len(missing)} samples have no surface label')
            for s in sorted({surf[p] for p in pids}):
                groups[f'surface: {s}'] = np.array([surf[p] == s for p in pids])
        if loc:
            for s in sorted({loc[p] for p in pids}):
                groups[f'location: {s}'] = np.array([loc[p] == s for p in pids])
        groups['whole'] = np.ones(len(pids), bool)
        runs = sorted({U[p]['run'] for p in pids})
        idx = {u: np.array([i for i, p in enumerate(pids) if U[p]['run'] == u]) for u in runs}
        rng = np.random.default_rng(a.seed)
        boots = [np.concatenate([idx[u] for u in rng.choice(runs, len(runs))]) for _ in range(a.n_boot)]
        t = np.array([U[p]['target'] for p in pids])
        cu = np.array([U[p]['constant'] for p in pids]); cg = np.array([G[p]['constant'] for p in pids])
        models = [m for m in MODELS if all(m in U[p] and m in G[p] for p in pids)]
        res = {'n': len(pids), 'n_runs': len(runs), 'label_sd': float(np.std(t)), 'models': {}}
        for m in models:
            pu = np.array([U[p][m] for p in pids]); pg = np.array([G[p][m] for p in pids])
            res['models'][m] = {}
            for gname, mask in groups.items():
                if mask.sum() < 2:
                    continue
                bs = {'du': [], 'dg': [], 'diff': [], 'pct': []}
                for b in boots:
                    b = b[mask[b]]
                    if len(b) < 2:
                        continue
                    ru, rg = rmse(pu[b], t[b]), rmse(pg[b], t[b])
                    bs['du'].append(ru - rmse(cu[b], t[b])); bs['dg'].append(rg - rmse(cg[b], t[b]))
                    bs['diff'].append(rg - ru); bs['pct'].append(100 * (rg - ru) / rg if rg > 0 else np.nan)
                ci = {k: np.nanpercentile(v, [2.5, 97.5]).tolist() for k, v in bs.items()}
                ru, rg = rmse(pu[mask], t[mask]), rmse(pg[mask], t[mask])
                r = {'n': int(mask.sum()), 'n_runs': len({U[p]['run'] for p, k in zip(pids, mask) if k}),
                     'rmse_uav': ru, 'rmse_ugv': rg, 'const_uav': rmse(cu[mask], t[mask]),
                     'const_ugv': rmse(cg[mask], t[mask]), 'label_sd': float(np.std(t[mask])),
                     'uav_minus_const': ru - rmse(cu[mask], t[mask]), 'uav_minus_const_ci': ci['du'],
                     'ugv_minus_const': rg - rmse(cg[mask], t[mask]), 'ugv_minus_const_ci': ci['dg'],
                     'ugv_minus_uav': rg - ru, 'ugv_minus_uav_ci': ci['diff'],
                     'paper_pct': 100 * (rg - ru) / rg if rg > 0 else float('nan'), 'paper_pct_ci': ci['pct']}
                r['uav_works'] = r['uav_minus_const_ci'][1] < 0
                r['ugv_works'] = r['ugv_minus_const_ci'][1] < 0
                r['verdict'] = ('UAV better' if ci['diff'][0] > 0 else 'UGV better' if ci['diff'][1] < 0
                                else 'no reliable difference')
                res['models'][m][gname] = r
        out['metrics'][metric] = res
        lines += [f'## {metric}  ({len(pids)} samples, {len(runs)} runs, label sd {res["label_sd"]:.3f})', '',
                  '| model | row | n | const | RMSE UAV (−const [CI]) | RMSE UGV (−const [CI]) | UGV − UAV [CI] | '
                  '100·(UGV−UAV)/UGV [CI] | verdict |', '|---|---|---|---|---|---|---|---|---|']
        for m, rows in res['models'].items():
            for gname, r in rows.items():
                f = lambda x, c: f'{x:+.3f} [{c[0]:+.3f}, {c[1]:+.3f}]'  # noqa: E731
                lines.append(
                    f'| {m} | {gname} | {r["n"]} | {r["const_uav"]:.3f} | {r["rmse_uav"]:.3f} '
                    f'({f(r["uav_minus_const"], r["uav_minus_const_ci"])}{"" if r["uav_works"] else " ✗"}) | '
                    f'{r["rmse_ugv"]:.3f} ({f(r["ugv_minus_const"], r["ugv_minus_const_ci"])}'
                    f'{"" if r["ugv_works"] else " ✗"}) | {f(r["ugv_minus_uav"], r["ugv_minus_uav_ci"])} | '
                    f'{r["paper_pct"]:+.1f} % [{r["paper_pct_ci"][0]:+.1f}, {r["paper_pct_ci"][1]:+.1f}] | '
                    f'{r["verdict"]} |')
        lines.append('')
    lines.append('✗ = that view does NOT beat the training-mean constant in that row (CI not below 0).')
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / 'table1.json').write_text(json.dumps(out, indent=1))
    (a.out / 'TABLE1.md').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()

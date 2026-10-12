#!/usr/bin/env python3
"""Addendum E results: (B1) ensemble of drone + front predictions, (B2) fused drone|front input, (C) camera-mount
sensitivity. REAL data; read-only on results. Paired cluster bootstrap over spatial blocks (5000), seeds averaged,
out-of-fold. Writes results/20261010_s3_front_camera/FUSION_SENSITIVITY.md and .json.
"""

if __package__:
    from .output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
else:
    try:
        from output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
    except ModuleNotFoundError:  # importlib file-based loading from repository tests
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
import glob
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
O = ROOT / 'results/20261010_s3_front_camera'
FALLBACK = {'transition', 'unannotated', ''}


def preds(run, model='resnet18'):
    P = defaultdict(list); C = {}
    for f in glob.glob(str(run / 'fold_*' / f'{model}_s*_ev' / 'predictions.json')):
        for r in json.load(open(f)):
            P[r['patch_id']].append(r[model]); C[r['patch_id']] = (r['constant'], Path(f).parent.parent.name)
    return {k: float(np.mean(v)) for k, v in P.items()}, C


def boot(y, blk, cols, pairs, nb=5000, seed=0):
    rng = np.random.default_rng(seed); ub = np.unique(blk); mem = {b: np.flatnonzero(blk == b) for b in ub}
    rm = lambda p, ix: np.sqrt(np.mean((p[ix] - y[ix]) ** 2)); d = {pq: [] for pq in pairs}
    for _ in range(nb):
        ix = np.concatenate([mem[b] for b in rng.choice(ub, len(ub))])
        for a, b in pairs:
            d[(a, b)].append(rm(cols[a], ix) - rm(cols[b], ix))
    allix = np.arange(len(y))
    return {f'{a} - {b}': dict(point=float(rm(cols[a], allix) - rm(cols[b], allix)), ci=[float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))])
            for (a, b), v in d.items()}, {k: float(rm(v, allix)) for k, v in cols.items()}


def oracle(S, ids, metric, const):
    y = {s['patch_id']: s[metric] for s in S}; t = {s['patch_id']: s['terrain'] for s in S}
    out = {}
    for i in ids:
        fold = const[i][1]; tr = [j for j in y if const.get(j, (0, None))[1] != fold]
        same = [y[j] for j in tr if t[j] == t[i]]
        out[i] = float(np.mean(same)) if t[i] not in FALLBACK and same else const[i][0]
    return out


def main():
    overwrite = consume_overwrite_flag()
    guard_outputs([O / 'FUSION_SENSITIVITY.md', O / 'fusion_sensitivity.json'], overwrite=overwrite)
    res = {}; L = ['# Addendum E — drone + front camera together (B) and camera-mount sensitivity (C)', '',
                   'REAL data, 885 paired patches (C: each variant\'s own paired set), 5 spatial-block folds, ResNet18, 3 seeds averaged. '
                   'Δ = RMSE(first) − RMSE(second); 95 % paired cluster bootstrap over blocks.', '']
    S = json.load(open(ROOT / 'datasets/20261010_jackal_s3_pair_drone/dataset.json'))['samples']; SS = {s['patch_id']: s for s in S}
    L += ['## B — fusion', '', '| target | RMSE drone | RMSE front | RMSE ensemble (B1) | RMSE fused (B2) | RMSE surface oracle | B2 − best single [CI] | B2 − oracle [CI] | B1 − oracle [CI] |',
          '|---|---|---|---|---|---|---|---|---|']
    for metric in ('Mz', 'Momega', 'E_motor_J'):
        pu, cu = preds(O / f'pair_drone_{metric}'); pf, _ = preds(O / f'pair_front_{metric}'); pz, _ = preds(O / f'pair_fused_{metric}')
        ids = sorted(set(pu) & set(pf) & set(pz))
        y = np.array([SS[i][metric] for i in ids]); blk = np.array([SS[i]['run_id'] for i in ids])
        orc = oracle(S, ids, metric, cu)
        cols = dict(drone=np.array([pu[i] for i in ids]), front=np.array([pf[i] for i in ids]), fused=np.array([pz[i] for i in ids]),
                    oracle=np.array([orc[i] for i in ids]), constant=np.array([cu[i][0] for i in ids]))
        cols['ensemble'] = (cols['drone'] + cols['front']) / 2
        best = 'drone' if np.sqrt(np.mean((cols['drone'] - y) ** 2)) <= np.sqrt(np.mean((cols['front'] - y) ** 2)) else 'front'
        d, r = boot(y, blk, cols, [('fused', best), ('fused', 'oracle'), ('ensemble', 'oracle'), ('fused', 'constant'), ('ensemble', best)])
        res[f'B|{metric}'] = dict(n=len(ids), rmse=r, diffs=d, best_single=best)
        f = (lambda v: f'{v:.1f}') if metric == 'E_motor_J' else (lambda v: f'{v:.4f}')
        ci = lambda k: f"{f(d[k]['point'])} [{f(d[k]['ci'][0])}, {f(d[k]['ci'][1])}]"
        L.append(f"| {metric} | {f(r['drone'])} | {f(r['front'])} | {f(r['ensemble'])} | {f(r['fused'])} | {f(r['oracle'])} | "
                 f"{ci(f'fused - {best}')} ({best}) | {ci('fused - oracle')} | {ci('ensemble - oracle')} |")
    L += ['', '## C — camera-mount sensitivity (Mz)', '', '| mount (height, tilt up) | n | RMSE drone | RMSE front | front − drone [CI] |', '|---|---|---|---|---|']
    pu, _ = preds(O / 'pair_drone_Mz'); pf, _ = preds(O / 'pair_front_Mz'); ids = sorted(set(pu) & set(pf))
    y = np.array([SS[i]['Mz'] for i in ids]); blk = np.array([SS[i]['run_id'] for i in ids])
    d, r = boot(y, blk, dict(front=np.array([pf[i] for i in ids]), drone=np.array([pu[i] for i in ids])), [('front', 'drone')])
    res['C|main 0.50 m, 3.5°'] = dict(n=len(ids), rmse=r, diffs=d)
    L.append(f"| **0.50 m, 3.5° (main)** | {len(ids)} | {r['drone']:.3f} | {r['front']:.3f} | {d['front - drone']['point']:+.3f} [{d['front - drone']['ci'][0]:+.3f}, {d['front - drone']['ci'][1]:+.3f}] |")
    for V in ('h0.45_up2.0', 'h0.45_up5.0', 'h0.55_up2.0', 'h0.55_up5.0'):
        Sv = {s['patch_id']: s for s in json.load(open(ROOT / f'datasets/20261010_jackal_s3_sens_{V}_pair_drone/dataset.json'))['samples']}
        pu, _ = preds(O / 'sensitivity' / f'{V}_drone_Mz'); pf, _ = preds(O / 'sensitivity' / f'{V}_front_Mz'); ids = sorted(set(pu) & set(pf))
        y = np.array([Sv[i]['Mz'] for i in ids]); blk = np.array([Sv[i]['run_id'] for i in ids])
        d, r = boot(y, blk, dict(front=np.array([pf[i] for i in ids]), drone=np.array([pu[i] for i in ids])), [('front', 'drone')])
        res[f'C|{V}'] = dict(n=len(ids), rmse=r, diffs=d)
        h, t = V[1:5], V.split('up')[1]
        L.append(f"| {h} m, {t}° | {len(ids)} | {r['drone']:.3f} | {r['front']:.3f} | {d['front - drone']['point']:+.3f} [{d['front - drone']['ci'][0]:+.3f}, {d['front - drone']['ci'][1]:+.3f}] |")
    (O / 'FUSION_SENSITIVITY.md').write_text('\n'.join(L) + '\n'); json.dump(res, open(O / 'fusion_sensitivity.json', 'w'), indent=1)
    print('\n'.join(L))


if __name__ == '__main__':
    main()

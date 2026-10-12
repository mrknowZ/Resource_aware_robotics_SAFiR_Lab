#!/usr/bin/env python3
"""Leak controls for the whole-frame DINOv2 result (Addendum L post-hoc head). REAL data, GPU.

The paper-protocol head on whole-frame features beat both the crop and the surface type within session 3. Before
believing it, three controls (all with the same head, folds and bootstrap as dino_whole_frame.py):
  1. Robot masked: features re-extracted with every pixel within 1.0 m of the robot blanked before DINOv2
     (features_maskrobot1.npz). If the gain came from the robot's position (direction of travel -> up/downhill),
     it disappears.
  2. Block cores only (J1): test patches more than 10 m from every training patch of the same coordinate frame.
     If the gain came from frames shared across block edges, it disappears in the cores.
  3. Surroundings only: the ring 0.75–2.25 m around each patch WITHOUT the patch itself (robot masked). If this alone
     predicts as well, the model reads the place/context, not the ground under the wheels.
Writes results/20261012_dino_whole_frame/CONTROLS.md and controls.json.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dino_whole_frame as W  # noqa: E402


def main():
    S = json.load(open(W.D / 'dataset.json'))['samples']; pidx = {s['patch_id']: i for i, s in enumerate(S)}
    z0 = np.load(W.OUT / 'features.npz'); z1 = np.load(W.OUT / 'features_maskrobot1.npz')
    C = dict(zip(z0['patch_id'], z0['whole'])); Cm = dict(zip(z1['patch_id'], z1['whole'])); Rg = dict(zip(z1['ring_id'], z1['ring']))
    common = sorted(set(C) & set(Cm) & set(Rg)); idx = [pidx[p] for p in common]
    crop = W.crop_features(S, idx); Sk = [S[i] for i in idx]
    surfs = sorted({s['terrain'] for s in Sk}); A = np.array([[s['terrain'] == u for u in surfs] for s in Sk], float)
    X = {'A surface': A, 'B crop': np.array([crop[s['patch_id']] for s in Sk]), 'C whole': np.array([C[s['patch_id']] for s in Sk]),
         'C whole, robot masked': np.array([Cm[s['patch_id']] for s in Sk]), 'R surroundings only, robot masked': np.array([Rg[s['patch_id']] for s in Sk])}
    cl = np.array([s['site_id'] for s in Sk]); xy = np.array([s['xy_yaw'][:2] for s in Sk]); src = np.array([s['image_source'] for s in Sk])
    folds = {'J1': json.load(open(W.D / 'folds_s3_blocks5.json')), 'J2': json.load(open(W.D / 'folds_cross_day.json'))}
    res = {}; L = ['# Leak controls for the whole-frame DINOv2 result (post-hoc, paper-protocol head, 3 seeds)', '',
                   f'{len(Sk)} patches with all features. Δ vs B crop and vs A surface; PASS = 95 % CI < 0.', '']
    for J, FD in folds.items():
        for metric in ('Mz',):
            y = np.array([s[metric] for s in Sk]); P = {k: np.full(len(Sk), np.nan) for k in X}; core = np.zeros(len(Sk), bool)
            for fd in FD:
                te = np.array([s[fd['field']] in set(fd['test']) for s in Sk]); tr = np.array([s[fd['field']] in set(fd['train']) for s in Sk])
                if tr.sum() < 30 or te.sum() == 0:
                    continue
                for k, M in X.items():
                    if k == 'A surface':
                        f, _ = W.ridge_fit(M[tr], y[tr]); P[k][te] = f(M[te])
                    else:
                        P[k][te] = W.mlp_head(M[tr], y[tr], M[te])
                for i in np.flatnonzero(te):
                    same = tr & (src == src[i])
                    core[i] = (not same.any()) or np.hypot(*(xy[same] - xy[i]).T).min() > 10.0
            subsets = {'all test patches': np.ones(len(Sk), bool)}
            if J == 'J1':
                subsets['block cores (> 10 m from training)'] = core
            for sname, m0 in subsets.items():
                ok = m0 & np.all([np.isfinite(P[k]) for k in X], 0); yy, cc = y[ok], cl[ok]
                R = {k: float(np.sqrt(np.mean((P[k][ok] - yy) ** 2))) for k in X}
                L += [f'## {J} — {metric} — {sname} (n = {int(ok.sum())})', '', '| features | RMSE | − B crop [95 % CI] | verdict | − A surface [95 % CI] | verdict |', '|---|---|---|---|---|---|']
                for k in X:
                    rb = W.boot(yy, P[k][ok], P['B crop'][ok], cc) if k != 'B crop' else None
                    ra = W.boot(yy, P[k][ok], P['A surface'][ok], cc) if k != 'A surface' else None
                    res[f'{J}|{metric}|{sname}|{k}'] = dict(rmse=R[k], vs_crop=rb, vs_surface=ra, n=int(ok.sum()))
                    f3 = lambda d: f"{d['point']:+.3f} [{d['ci'][0]:+.3f}, {d['ci'][1]:+.3f}] | {d['verdict']}" if d else '– | –'
                    L.append(f'| {k} | {R[k]:.3f} | {f3(rb)} | {f3(ra)} |')
                L.append('')
    json.dump(res, open(W.OUT / 'controls.json', 'w'), indent=1, default=float)
    (W.OUT / 'CONTROLS.md').write_text('\n'.join(L) + '\n'); print('\n'.join(L))


if __name__ == '__main__':
    main()

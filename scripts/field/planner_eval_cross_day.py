#!/usr/bin/env python3
"""Offline planner evaluation with MEASURED outcomes from other days (closing plan 3.4). REAL data; nothing moves a robot.

Plan on the s3 R1 drone-map predictions (results/20261010_s3_deployment/r1_{Mz,E_motor_J}/costmap.npz; ResNet18
trained on s3 labels only). Score with labels MEASURED on other days: s1 (26 Sep) and s2 (4 Oct) patches,
LiDAR-registered into the s3 R1 frame (≈ ±1 m), averaged in 1 m cells. No s1/s2 label is used for planning.
Domain (fail-closed): a cell is passable only if it has a prediction AND a measured value (so every route can be
scored; unknown is blocked, never cheap).
Planners (ml/costmap/multiobjective.py, Dijkstra, 0.25 m cells):
  P0 shortest (time only); P2 least predicted vibration (+0.1 × time); P3 least predicted energy + time.
Time = length / (0.898 × v_ref), speed ratio learned on s3 (route_level_prior_map.py).
Start/goal pairs: random cells 30–120 m apart (straight-line) in the same connected domain, fixed seed; pairs where all
planners return the same path are counted but carry no comparison.
Measured per route: mean Mz (cells), energy = Σ step × measured energy per metre, length, time.
Paired comparison P2 − P0 and P3 − P0 over pairs (bootstrap over start cells' 10 m blocks).
Writes results/20261011_planner_cross_day/{RESULTS.md, results.json, example.png}.
"""

if __package__:
    from .output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
else:
    try:
        from output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
    except ModuleNotFoundError:  # importlib file-based loading from repository tests
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
import csv
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT))
from ml.costmap import multiobjective as mo  # noqa: E402

DEP = ROOT / 'results/20261010_s3_deployment'; REG = ROOT / 'results/20261011_session_registration'
OUT = ROOT / 'results/20261011_planner_cross_day'; RATIO, VREF = 0.898, 0.6


def main():
    overwrite = consume_overwrite_flag()
    guard_outputs([OUT], overwrite=overwrite)
    OUT.mkdir(parents=True, exist_ok=True)
    z = np.load(DEP / 'r1_Mz/costmap.npz'); mz = z['cost']; x0, y0, cell = float(z['x0']), float(z['y0']), float(z['cell'])
    ze = np.load(DEP / 'r1_E_motor_J/costmap.npz'); en = ze['cost'] / 1.5          # predicted motor J per metre
    S = {s['patch_id']: s for s in json.load(open(ROOT / 'datasets/20261011_prior_map_v5/dataset.json'))['samples']}
    H, W = mz.shape; acc = {}
    for ses in ('s1', 's2'):
        for r in csv.DictReader(open(REG / f'registered_patches_{ses}.csv')):
            if r['target'] != 's3r1' or r['status'] != 'ACCEPT' or r['patch_id'] not in S:
                continue
            s = S[r['patch_id']]; i, j = int((float(r['y']) - y0) // 1.0), int((float(r['x']) - x0) // 1.0)
            acc.setdefault((i, j), []).append((s['Mz'], s['E_motor_J'] / 1.5, s['Momega'], ses))
    Mm = np.full((H, W), np.nan); Me = np.full((H, W), np.nan); Ms = np.full((H, W), '', object)
    k = int(round(1.0 / cell))
    for (i, j), v in acc.items():
        a = np.array([[q[0], q[1]] for q in v]); r0, c0 = i * k, j * k
        if 0 <= r0 < H and 0 <= c0 < W:
            Mm[r0:r0 + k, c0:c0 + k] = a[:, 0].mean(); Me[r0:r0 + k, c0:c0 + k] = a[:, 1].mean(); Ms[r0:r0 + k, c0:c0 + k] = v[0][3]
    dom = np.isfinite(mz) & np.isfinite(en) & np.isfinite(Mm)
    print('domain cells', int(dom.sum()), 'of predicted', int(np.isfinite(mz).sum()))
    vib = np.where(dom, mz, np.nan)
    L_ = mo.CostLayers(cell_m=cell, vibration=vib, blocked=~dom, v_ref=VREF, speed_ratio=np.full((H, W), RATIO),
                       energy_per_m=np.where(dom, en, np.nan), labels={'vibration': 'predicted Mz, s3 ResNet18', 'energy_per_m': 'predicted motor J/m, s3 ResNet18'})
    PL = {'P0_shortest': mo.Weights(w_T=1.0, w_M=0.0), 'P2_vibration': mo.Weights(w_T=0.1, w_M=1.0), 'P3_energy_time': mo.Weights(w_T=10.0, w_E=1.0, w_M=0.0)}
    safety = mo.Safety(research_fallback='cross-day offline comparison lacks physical clearance/tilt layers; not navigation')
    from scipy import ndimage
    lab, n = ndimage.label(dom, structure=np.ones((3, 3))); rng = np.random.default_rng(0); cells = np.argwhere(dom); rows = []
    tries = 0
    while len(rows) < 150 and tries < 3000:
        tries += 1
        a, b = cells[rng.integers(len(cells))], cells[rng.integers(len(cells))]
        if lab[tuple(a)] != lab[tuple(b)] or not (30 <= np.hypot(*(a - b)) * cell <= 120):
            continue
        out = {}
        for name, w in PL.items():
            try:
                path, _ = mo.plan(L_, w, safety, tuple(a), tuple(b))
            except ValueError:
                out = None; break
            idx = tuple(np.array(path).T); steps = np.r_[0, np.hypot(*np.diff(np.array(path), axis=0).T) * cell]
            length = float(steps.sum())
            out[name] = dict(length=length, time=length / (RATIO * VREF), Mz_meas=float(np.mean(Mm[idx])), E_meas=float(np.sum(steps * Me[idx])),
                             Mz_pred=float(np.mean(mz[idx])), E_pred=float(np.sum(steps * en[idx])), path=path)
        if not out:
            continue
        same = out['P0_shortest']['path'] == out['P2_vibration']['path'] == out['P3_energy_time']['path']
        rows.append(dict(start=a.tolist(), goal=b.tolist(), blk=f'{a[0] // 40}_{a[1] // 40}', identical=same,
                         **{f'{p}_{k}': v[k] for p, v in out.items() for k in ('length', 'time', 'Mz_meas', 'E_meas', 'Mz_pred', 'E_pred')}))
    R = {k: np.array([r[k] for r in rows]) for k in rows[0] if k not in ('start', 'goal')}
    diff = ~R['identical']; res = dict(research_fallback=safety.research_fallback, navigation_authorized=False, pairs=len(rows), pairs_with_different_routes=int(diff.sum()), domain_cells=int(dom.sum()))

    def boot(d, blk, nb=5000):
        g = np.random.default_rng(1); ub = np.unique(blk); mem = {u: np.flatnonzero(blk == u) for u in ub}; m = []
        for _ in range(nb):
            ix = np.concatenate([mem[u] for u in g.choice(ub, len(ub))]); m.append(d[ix].mean())
        return [float(d.mean()), float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))]
    L = ['# Planner evaluated with outcomes MEASURED on other days (REAL, offline)', '',
         'Plans on the s3 drone-map predictions; routes scored with s1/s2 labels (26 Sep, 4 Oct) in 1 m cells; only cells with',
         f"both a prediction and a measurement are passable. Pairs: {len(rows)}; with different routes: {int(diff.sum())}.", '',
         '| comparison (on pairs with different routes) | Δ length m | Δ time s | Δ measured mean Mz [95 % CI] | Δ measured energy J [95 % CI] | Δ predicted mean Mz | Δ predicted energy J |',
         '|---|---|---|---|---|---|---|']
    for p in ('P2_vibration', 'P3_energy_time'):
        if diff.sum() < 3:
            break
        d = {k: (R[f'{p}_{k}'] - R[f'P0_shortest_{k}'])[diff] for k in ('length', 'time', 'Mz_meas', 'E_meas', 'Mz_pred', 'E_pred')}
        bz, be = boot(d['Mz_meas'], R['blk'][diff]), boot(d['E_meas'], R['blk'][diff])
        res[p] = {k: float(v.mean()) for k, v in d.items()} | dict(Mz_meas_ci=bz, E_meas_ci=be,
                 rel_Mz_meas_pct=float(np.mean(d['Mz_meas'] / R['P0_shortest_Mz_meas'][diff]) * 100),
                 rel_E_meas_pct=float(np.mean(d['E_meas'] / R['P0_shortest_E_meas'][diff]) * 100))
        L.append(f"| {p} − P0 | {d['length'].mean():+.1f} | {d['time'].mean():+.1f} | {bz[0]:+.3f} [{bz[1]:+.3f}, {bz[2]:+.3f}] ({res[p]['rel_Mz_meas_pct']:+.1f} %) | "
                 f"{be[0]:+.0f} [{be[1]:+.0f}, {be[2]:+.0f}] ({res[p]['rel_E_meas_pct']:+.1f} %) | {d['Mz_pred'].mean():+.3f} | {d['E_pred'].mean():+.0f} |")
    L += ['', 'Limits: routes stay on ground driven on s1/s2 (mostly one road and one grass field), registration ≈ ±1 m, energy relative only (C4 PARTIAL).']
    (OUT / 'RESULTS.md').write_text('\n'.join(L) + '\n'); json.dump(res, open(OUT / 'results.json', 'w'), indent=1); print('\n'.join(L))


if __name__ == '__main__':
    main()

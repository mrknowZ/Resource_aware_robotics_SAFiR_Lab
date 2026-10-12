#!/usr/bin/env python3
"""C5 route sheet: P0 (shortest) vs P2 (drone-prior, lowest predicted vibration) on a session-3 corridor, after the
OFFLINE SAFETY GATE of PROTOCOL.md Addendum G. Produces a printable sheet for a human-driven test. Nothing is sent
to any robot.

Safety gate (applied before any weighting; routes are planned only on cells that pass):
  - inside the drone-mapped corridor with a prediction (no unknown cells; unknown is never treated as safe);
  - ≥ --edge-m (0.5 m) from the corridor edge (distance transform of the valid-prediction mask);
  - predicted Mz ≤ the 99th percentile of MEASURED session-3 Mz (cells above it are lethal for both routes).
P0 = shortest path on gated cells. P2 = Dijkstra on predicted Mz + --distance-weight per metre on gated cells.
Section choice (rule fixed here, before driving): the --length window (start/goal on P0) with the largest predicted
mean-Mz reduction of P2 vs P0, among windows where the two routes are ≥ --min-sep m apart somewhere.
Predictions per route: length, time = length / --speed, mean and max Mz, mean Mω, energy = Σ predicted motor J per
1.5 m patch × length / 1.5. Cones: every 5 m along each route, numbered, with odometry coordinates relative to START.
Usage: route_sheet.py --corridor r1 --out DIR [--length 50]
"""

if __package__:
    from .output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
else:
    try:
        from output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
    except ModuleNotFoundError:  # importlib file-based loading from repository tests
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
import argparse
import csv
import json
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from ml.costmap.feasibility import exact_cell, validate_path_feasibility, require_feasible
from ml.costmap.costmap import dijkstra  # noqa: E402

DEP = ROOT / 'results/20261010_s3_deployment'


def load(c, m):
    z = np.load(DEP / f'{c}_{m}/costmap.npz')
    return z['cost'], float(z['x0']), float(z['y0']), float(z['cell'])


def path_xy(path, x0, y0, cell):
    return np.array([[x0 + (cc + 0.5) * cell, y0 + (rr + 0.5) * cell] for rr, cc in path])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--corridor', default='r1'); ap.add_argument('--out', required=True, type=Path)
    ap.add_argument('--length', type=float, default=50.0); ap.add_argument('--edge-m', type=float, default=0.5)
    ap.add_argument('--distance-weight', type=float, default=0.2); ap.add_argument('--min-sep', type=float, default=1.5)
    ap.add_argument('--speed', type=float, default=0.536, help='measured median driving speed, sessions 1-3 (m/s)')
    add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs([a.out], overwrite=a.overwrite); a.out.mkdir(parents=True, exist_ok=True)
    mz, x0, y0, cell = load(a.corridor, 'Mz'); mo, *_ = load(a.corridor, 'Momega'); en, *_ = load(a.corridor, 'E_motor_J')
    ses = 's3r1' if a.corridor == 'r1' else 's3r2'
    meas = np.array([float(r['Mz']) for r in csv.DictReader(open(ROOT / f'results/20261008_jackal_s3_drone_patches/labels_smooth05/{ses}_patch_1p5m.csv'))])
    mz_lethal = float(np.percentile(meas, 99))
    valid = np.isfinite(mz) & np.isfinite(mo) & np.isfinite(en)
    edge = cv2.distanceTransform(valid.astype(np.uint8), cv2.DIST_L2, 5) * cell
    gate = valid & (edge >= a.edge_m) & (mz <= mz_lethal)
    gate_stats = dict(valid_cells=int(valid.sum()), passing_cells=int(gate.sum()), lethal_cells=int((valid & (mz > mz_lethal)).sum()),
                      mz_lethal_threshold=mz_lethal, edge_m=a.edge_m)
    flat = np.where(gate, 0.0, np.nan); cost2 = np.where(gate, mz, np.nan)
    # full-corridor P0 to define candidate windows
    rows, cols = np.nonzero(gate)
    ref = np.array(json.load(open(DEP / f'{a.corridor}_Mz/route_shortest.json'))['waypoints_odom'])
    def cell_of(p):
        return exact_cell(p, gate.shape, x0, y0, cell)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(ref, axis=0).T))]
    best = None; tried = []
    for st in np.arange(0, s[-1] - a.length, 5.0):
        i0, i1 = np.searchsorted(s, st), np.searchsorted(s, st + a.length)
        try:
            A, B = cell_of(ref[i0]), cell_of(ref[min(i1, len(ref) - 1)])
            p0, _ = dijkstra(flat, A, B, cell, distance_weight=1.0); p2, _ = dijkstra(cost2, A, B, cell, distance_weight=a.distance_weight)
        except ValueError:
            continue
        P0, P2 = path_xy(p0, x0, y0, cell), path_xy(p2, x0, y0, cell)
        sep = max(np.min(np.hypot(*(P2[:, None] - q).T), axis=0).max() for q in [P0]) if len(P0) else 0
        sep = float(np.max([np.min(np.hypot(P2[:, 0] - q[0], P2[:, 1] - q[1])) for q in P0]))
        m0 = float(np.mean([mz[r_, c_] for r_, c_ in p0])); m2 = float(np.mean([mz[r_, c_] for r_, c_ in p2]))
        tried.append(dict(start_s=float(st), sep_m=sep, mz_p0=m0, mz_p2=m2))
        if sep >= a.min_sep and (best is None or (m0 - m2) > best[0]):
            best = (m0 - m2, st, p0, p2, A, B)
    if best is None:
        raise SystemExit('no window with separated routes passed the gate')
    _, st, p0, p2, A, B = best
    def summ(p):
        require_feasible(validate_path_feasibility(p, mz, blocked=~gate, expected_start=A, expected_goal=B))
        P = path_xy(p, x0, y0, cell); L = float(np.hypot(*np.diff(P, axis=0).T).sum())
        z = np.array([mz[r_, c_] for r_, c_ in p]); w = np.array([mo[r_, c_] for r_, c_ in p]); e = np.array([en[r_, c_] for r_, c_ in p])
        return P, dict(length_m=round(L, 1), time_s=round(L / a.speed, 1), mean_Mz=round(float(z.mean()), 3), max_Mz=round(float(z.max()), 3),
                       mean_Momega=round(float(w.mean()), 4), energy_motor_J=round(float(e.mean() * L / 1.5), 0))
    (P0, s0), (P2, s2) = summ(p0), summ(p2); origin = P0[0]
    def cones(P):
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; ss = np.arange(0, d[-1], 5.0); ss = np.r_[ss, d[-1]]
        return [dict(id=k, s_m=round(float(v), 1), x_rel_m=round(float(np.interp(v, d, P[:, 0]) - origin[0]), 2),
                     y_rel_m=round(float(np.interp(v, d, P[:, 1]) - origin[1]), 2)) for k, v in enumerate(ss)]
    sheet = dict(navigation_authorized=False, registration_status='local_verified',
                 global_registration_status='global_unverified', energy_status='motor_proxy', energy_unit='J',
                 energy_idle_subtracted=False, energy_overall_status='PARTIAL', corridor=a.corridor, frame='session-3 odometry frame of this recording; positions relative to START',
                 section_start_s_on_full_P0=float(st), safety_gate=gate_stats, P0=s0, P2=s2,
                 predicted_difference=dict(mean_Mz=round(s2['mean_Mz'] - s0['mean_Mz'], 3), energy_J=round(s2['energy_motor_J'] - s0['energy_motor_J'], 0),
                                           time_s=round(s2['time_s'] - s0['time_s'], 1)),
                 cones_P0=cones(P0), cones_P2=cones(P2), start_odom=P0[0].round(3).tolist(), goal_odom=P0[-1].round(3).tolist(),
                 windows_tried=tried, selection_rule='largest predicted mean-Mz reduction with route separation >= %.1f m' % a.min_sep,
                 honesty='Predictions only. Cross-validated, the model equals surface type (no within-surface skill). '
                         'Absolute energy is not validated (C4 PARTIAL); relative energy between routes is supported.')
    json.dump(sheet, open(a.out / 'route_sheet.json', 'w'), indent=1)
    # figure on the mosaic
    m = np.load(DEP / f'mosaic_{a.corridor}.npz'); rgb = m['rgb'].copy(); res = float(m['res']); mx, my = float(m['x0']), float(m['y0'])
    allP = np.vstack([P0, P2]); lo = allP.min(0) - 6; hi = allP.max(0) + 6
    i0, i1 = int((lo[1] - my) / res), int((hi[1] - my) / res); j0, j1 = int((lo[0] - mx) / res), int((hi[0] - mx) / res)
    crop = rgb[max(i0, 0):i1, max(j0, 0):j1].copy(); toi = lambda P: np.c_[(P[:, 0] - mx) / res - max(j0, 0), (P[:, 1] - my) / res - max(i0, 0)].astype(np.int32)
    for P, col, cn, lab in ((P0, (40, 40, 40), sheet['cones_P0'], 'A'), (P2, (60, 60, 230), sheet['cones_P2'], 'B')):
        cv2.polylines(crop, [toi(P)], False, col, max(2, int(0.12 / res)))
        for c_ in cn:
            q = toi(np.array([[c_['x_rel_m'] + origin[0], c_['y_rel_m'] + origin[1]]]))[0]
            cv2.circle(crop, tuple(q), max(4, int(0.25 / res)), col, -1)
    crop = cv2.flip(crop, 0); k = max(1, int(round(0.03 / res))); crop = cv2.resize(crop, (crop.shape[1] // k, crop.shape[0] // k), interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(a.out / 'route_sheet_map.png'), crop)
    print(json.dumps({k: sheet[k] for k in ('safety_gate', 'P0', 'P2', 'predicted_difference', 'section_start_s_on_full_P0')}, indent=1))


if __name__ == '__main__':
    main()

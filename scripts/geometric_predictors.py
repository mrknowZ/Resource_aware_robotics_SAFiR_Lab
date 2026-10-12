#!/usr/bin/env python3
"""Geometric predictors of the trajectory-outcome model: discovered area A, closest obstacle d_min and slope per 2.5 m
segment, from a drone survey (no learning). Module: ml/trajectory/geometry.py.

Subcommands
  plans     predict A, d_min and slope for the paths of drive_plan.json files (scripts/plan_drive_paths.py output)
  validate  predict at the poses of logged LiDAR drives and compare with the measured labels (definitions of
            results/20261001_step2_brake_logging/lidar_check.py)

Inputs : survey frames (.json + .depth.npy beside it; the Husky's position in each .json is masked), drive plans or
         capture folders (Husky1/lidar/*.npy, Husky1/pose_world_frame.txt).
Outputs: <out>/plans.json + plans_segments.csv + heldout_plans.png, or <out>/validation.json +
         validation_segments.csv + validation.png. Every output records domain="simulation-survey".
Interpreter: .venv-terrain/bin/python (numpy, matplotlib). Run from the repository root.

Examples
  .venv-terrain/bin/python scripts/geometric_predictors.py plans \\
      --frames results/20260926_test_track_heldout/frames/heldout_N*_20m.json \\
      --plan resnet18=results/20261006_planner_models/plan_resnet18_s0_inflate2p5/drive_plan.json \\
      --out results/20261006_geometric_predictors/heldout_plans
  .venv-terrain/bin/python scripts/geometric_predictors.py validate \\
      --frames results/20260926_test_track/frames/v3_N*_20m.json \\
      --capture T2=experiments/20261001_132013_s2_brake02_capture --out results/20261006_geometric_predictors/validation
"""

if __package__:
    from .field.output_safety import guard_outputs, add_overwrite_argument
else:
    try:
        from field.output_safety import guard_outputs, add_overwrite_argument
    except ModuleNotFoundError:  # file-based test imports from the repository root
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument
import argparse
import csv
import glob
import json
import math
import subprocess
import sys
from dataclasses import asdict, replace
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from ml.trajectory.geometry import (AREA_CELL_M, SIM_HUSKY_LIDAR, VLP16, known_area_cells,  # noqa: E402
                                    measured_drive_labels, path_geometry, resample_path, segment_summary,
                                    survey_height_map)


def load_frames(paths):
    frames, husky = [], []
    for p in paths:
        p = Path(p).with_suffix('.json')
        meta = json.loads(p.read_text())
        frames.append((np.load(p.with_suffix('.depth.npy')), meta))
        if 'husky_ned' in meta:
            husky.append((round(meta['husky_ned'][1], 2), round(meta['husky_ned'][0], 2)))
    return frames, sorted(set(husky))


def lidar_model(a):
    base = {'sim': SIM_HUSKY_LIDAR, 'vlp16': VLP16}[a.lidar]
    kw = {k: v for k, v in (('height_m', a.height), ('area_range_m', a.range)) if v is not None}
    return replace(base, **kw)


def git_commit():
    try:
        return subprocess.check_output(['git', 'rev-parse', '--short', 'HEAD'], cwd=REPO, text=True).strip()
    except Exception:
        return 'unknown'


def build_map(a):
    frames, husky = load_frames(a.frames)
    hm = survey_height_map(frames, hfov_deg=a.depth_hfov, obstacle_m=a.obstacle_m, mask_xy=husky)
    return hm, [str(Path(p).with_suffix('.json')) for p in a.frames]


def write_csv(path, rows):
    if not rows:
        return
    keys = list(rows[0].keys())
    with open(path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(rows)


def rnd(x, k=3):
    return None if x is None or (isinstance(x, float) and not math.isfinite(x)) else round(float(x), k)


def cmd_plans(a):
    hm, frame_paths = build_map(a)
    model = lidar_model(a)
    known = known_area_cells(hm) if a.restrict_known else None
    out = {'domain': 'simulation-survey', 'git_commit': git_commit(), 'frames': frame_paths,
           'height_map': hm.info, 'lidar': asdict(model), 'pose_spacing_m': a.spacing, 'attitude': a.attitude,
           'segment_m': a.segment, 'area_region': 'survey_known_cells' if a.restrict_known else 'all_return_cells',
           'known_area_cells': len(known) if known is not None else None, 'plans': {}}
    seg_rows, drawn = [], []
    for spec in a.plan:
        label, path = spec.split('=', 1)
        plan = json.loads(Path(path).read_text())
        out['plans'][label] = {'drive_plan': path, 'paths': {}}
        for name, rec in plan['paths'].items():
            e, n, yaw, s = resample_path(rec['waypoints_en'], a.spacing)
            res = path_geometry(hm, {'e': e, 'n': n, 'yaw': yaw, 's': s}, model, a.segment,
                                attitude=a.attitude, restrict_cells=known)
            p = res['path']
            out['plans'][label]['paths'][name] = {k: (rnd(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else v)
                                                  for k, v in p.items()}
            for g in res['segments']:
                seg_rows.append({'plan': label, 'path': name, **{k: (rnd(v) if isinstance(v, float) else v) for k, v in g.items()}})
            drawn.append((label, name, np.c_[e, n], res))
            print(f"{label:9s} {name:9s} L {p['length_m']:5.1f} m  A {p['area_m2']:7.1f} m2  d_min(sim) "
                  f"{p['d_min_sim_m'] if p['d_min_sim_m'] is None else round(p['d_min_sim_m'], 2)}  clearance(map) "
                  f"{p['clearance_map_m']:.2f}  max slope {p['max_slope_deg']:.1f} deg", flush=True)
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / 'plans.json').write_text(json.dumps(out, indent=1))
    write_csv(a.out / 'plans_segments.csv', seg_rows)
    plot_plans(hm, drawn, a.out / 'heldout_plans.png')


def plot_plans(hm, drawn, path):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(13, 7.5))
    sur = np.ma.masked_invalid(hm.surface)
    ax[0].imshow(sur, origin='lower', extent=hm.grid.extent(), cmap='terrain')
    ob = hm.obstacle_xy()
    ax[0].scatter(ob[:, 0], ob[:, 1], s=1.5, c='k', label='obstacle cells (> 0.5 m)')
    styles = {'straight': '--', 'planned': '-', 'shortest': ':'}
    cols = {}
    for label, name, xy, res in drawn:
        c = cols.setdefault(label, f'C{len(cols)}')
        if name == 'straight' and label != drawn[0][0]:
            continue
        ax[0].plot(xy[:, 0], xy[:, 1], styles.get(name, '-'), color='w' if name == 'straight' else c, lw=2,
                   label=f'{label if name != "straight" else "all"} {name}')
        s = [r['s'] for r in res['per_pose']]; A = [r['area_m2'] for r in res['per_pose']]
        ax[1].plot(s, A, styles.get(name, '-'), color='k' if name == 'straight' else c, lw=1.6,
                   label=f"{label if name != 'straight' else 'all'} {name}: {res['path']['area_m2']:.0f} m², "
                         f"d_min {res['path']['d_min_sim_m'] if res['path']['d_min_sim_m'] is None else round(res['path']['d_min_sim_m'], 2)} m")
    ax[0].set_xlabel('East (m)'); ax[0].set_ylabel('North (m)'); ax[0].legend(fontsize=7, loc='lower left', markerscale=4)
    ax[0].set_title('Held-out track: drone surface height, obstacle cells, paths', fontsize=10)
    ax[1].set_xlabel('distance along path (m)'); ax[1].set_ylabel('predicted discovered area (m², 0.5 m cells ≤ 15 m)')
    ax[1].legend(fontsize=7); ax[1].grid(alpha=.3)
    ax[1].set_title('Predicted discovered area along each path (ray-cast, simulated LiDAR)', fontsize=10)
    fig.tight_layout(); fig.savefig(path, dpi=120); plt.close(fig)


def load_scans(cap):
    h = Path(cap) / 'Husky1'
    files = sorted(glob.glob(str(h / 'lidar/*.npy')), key=lambda f: float(Path(f).stem))
    if not files:
        raise SystemExit(f'{cap}: no LiDAR scans')
    return [(float(Path(f).stem), np.load(f)) for f in files], np.loadtxt(h / 'pose_world_frame.txt', ndmin=2)


def cmd_validate(a):
    hm, frame_paths = build_map(a)
    model = lidar_model(a)
    known = known_area_cells(hm)
    out = {'domain': 'simulation-survey', 'git_commit': git_commit(), 'frames': frame_paths, 'height_map': hm.info,
           'lidar': asdict(model), 'attitude': a.attitude, 'every_nth_scan': a.every,
           'known_area_cells': len(known), 'drives': {}}
    seg_rows, curves = [], {}
    for spec in a.capture:
        label, cap = spec.split('=', 1)
        scans, veh = load_scans(cap)
        rows, seen = measured_drive_labels(scans, veh, model, every=a.every, restrict_cells=known)
        _, seen_all = measured_drive_labels(scans, veh, model, every=a.every)
        poses = {k: [r[k] for r in rows] for k in ('e', 'n', 'yaw', 's', 'quat')}
        pred = path_geometry(hm, poses, model, a.segment, attitude=a.attitude, restrict_cells=known)
        P = pred['cells']
        dm = [r['d_min_m'] for r in rows if r['d_min_m'] is not None]
        m_area, p_area = len(seen) * AREA_CELL_M ** 2, len(P) * AREA_CELL_M ** 2
        m_d = min(dm) if dm else None
        p_d = pred['path']['d_min_sim_m']
        spacing = float(np.median(np.diff([r['s'] for r in rows]))) if len(rows) > 1 else None
        rec = {'capture': cap, 'scans_used': len(rows), 'median_pose_spacing_m': rnd(spacing),
               'measured': {'area_all_m2': len(seen_all) * AREA_CELL_M ** 2, 'area_known_m2': m_area, 'd_min_m': rnd(m_d)},
               'predicted': {'area_known_m2': p_area, 'd_min_sim_m': rnd(p_d), 'clearance_map_m': rnd(pred['path']['clearance_map_m']),
                             'unknown_beam_fraction': rnd(pred['path']['unknown_beam_fraction'], 4),
                             'max_slope_deg': rnd(pred['path']['max_slope_deg'], 2)},
               'area_error_pct': rnd(100 * (p_area - m_area) / m_area, 2) if m_area else None,
               'jaccard_cells': rnd(len(P & seen) / max(1, len(P | seen))),
               'd_min_error_m': rnd(p_d - m_d) if (p_d is not None and m_d is not None) else None,
               'clearance_map_error_m': rnd(pred['path']['clearance_map_m'] - m_d) if m_d is not None else None}
        out['drives'][label] = rec
        ms = segment_summary(rows, a.segment)
        ps = {g['segment']: g for g in pred['segments']}
        for g in ms:
            q = ps.get(g['segment'], {})
            seg_rows.append({'drive': label, 'segment': g['segment'], 'n_scans': g['n_scans'],
                             'measured_new_area_m2': g['new_area_m2'], 'predicted_new_area_m2': q.get('new_area_m2'),
                             'measured_d_min_m': rnd(g['d_min_m']), 'predicted_d_min_sim_m': rnd(q.get('d_min_sim_m')),
                             'predicted_clearance_map_m': rnd(q.get('clearance_map_m')),
                             'slope_deg': rnd(q.get('slope_deg'), 2), 'pitch_deg': rnd(q.get('pitch_deg'), 2),
                             'roll_deg': rnd(q.get('roll_deg'), 2)})
        curves[label] = ([r['s'] for r in rows], [r['area_m2'] for r in rows], [r['area_m2'] for r in pred['per_pose']])
        print(f"{label:6s} scans {len(rows):3d}  area meas {m_area:7.1f} pred {p_area:7.1f} ({rec['area_error_pct']:+.1f} %, "
              f"J {rec['jaccard_cells']:.2f})  d_min meas {m_d if m_d is None else round(m_d, 2)} pred(sim) "
              f"{p_d if p_d is None else round(p_d, 2)} map {pred['path']['clearance_map_m']:.2f}", flush=True)
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / 'validation.json').write_text(json.dumps(out, indent=1))
    write_csv(a.out / 'validation_segments.csv', seg_rows)
    plot_validation(out, seg_rows, curves, a.out / 'validation.png')


def plot_validation(out, seg_rows, curves, path):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 3, figsize=(16, 5))
    for i, (label, (s, m, p)) in enumerate(curves.items()):
        c = f'C{i % 10}'
        ax[0].plot(s, m, '-', color=c, lw=1.4, label=f'{label} measured')
        ax[0].plot(s, p, '--', color=c, lw=1.2)
    ax[0].set_xlabel('distance driven (m)'); ax[0].set_ylabel('discovered area, known region (m²)')
    ax[0].set_title('Area along each drive: measured (solid) vs predicted (dashed)', fontsize=10); ax[0].legend(fontsize=6)
    mx = [r['measured_new_area_m2'] for r in seg_rows if r['predicted_new_area_m2'] is not None]
    px = [r['predicted_new_area_m2'] for r in seg_rows if r['predicted_new_area_m2'] is not None]
    ax[1].scatter(mx, px, s=10); lim = max(mx + px + [1]) * 1.05
    ax[1].plot([0, lim], [0, lim], 'k:', lw=1); ax[1].set_xlabel('measured new area per 2.5 m segment (m²)')
    ax[1].set_ylabel('predicted (m²)'); ax[1].set_title('Per-segment new area', fontsize=10)
    md = [(r['measured_d_min_m'], r['predicted_d_min_sim_m'], r['predicted_clearance_map_m']) for r in seg_rows
          if r['measured_d_min_m'] is not None and r['predicted_d_min_sim_m'] is not None]
    if md:
        md = np.array(md, float)
        ax[2].scatter(md[:, 0], md[:, 1], s=10, label='ray-cast (same label as measured)')
        ax[2].scatter(md[:, 0], md[:, 2], s=10, marker='x', label='map clearance (no occlusion)')
        lim = np.nanmax(md[np.isfinite(md)]) * 1.05
        ax[2].plot([0, lim], [0, lim], 'k:', lw=1)
    ax[2].set_xlabel('measured d_min per segment (m)'); ax[2].set_ylabel('predicted (m)')
    ax[2].set_title('Per-segment closest obstacle', fontsize=10); ax[2].legend(fontsize=7)
    fig.suptitle('Geometric predictors vs simulated LiDAR, seed-0 track (simulation; poses = measured scan poses)', fontsize=11)
    fig.tight_layout(); fig.savefig(path, dpi=120); plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    for name in ('plans', 'validate'):
        p = sub.add_parser(name)
        p.add_argument('--frames', nargs='+', required=True, help='survey frames (.json/.png; .depth.npy beside)')
        p.add_argument('--out', type=Path, required=True)
        p.add_argument('--lidar', choices=('sim', 'vlp16'), default='sim', help='sim = the measured simulator LiDAR (±10°)')
        p.add_argument('--height', type=float, help='sensor height above the ground (m); default from the LiDAR model')
        p.add_argument('--range', type=float, help='area range R (m); default 15')
        p.add_argument('--attitude', choices=('ground', 'flat', 'quat'), default='ground')
        p.add_argument('--segment', type=float, default=2.5)
        p.add_argument('--depth-hfov', type=float, default=90.0)
        p.add_argument('--obstacle-m', type=float, default=0.5, help='obstacle cell: higher than this above the local ground')
    sub.choices['plans'].add_argument('--plan', nargs='+', required=True, metavar='LABEL=drive_plan.json')
    sub.choices['plans'].add_argument('--spacing', type=float, default=0.35, help='pose (scan) spacing along the path (m)')
    sub.choices['plans'].add_argument('--restrict-known', action='store_true',
                                       help='count area only on known survey cells, matching validate area_known_m2')
    sub.choices['validate'].add_argument('--capture', nargs='+', required=True, metavar='LABEL=capture_dir')
    sub.choices['validate'].add_argument('--every', type=int, default=2, help='use every n-th scan (lidar_check.py: 2)')
    add_overwrite_argument(ap)
    a = ap.parse_args()
    guard_outputs([a.out], overwrite=a.overwrite)
    if a.cmd == 'validate' and a.attitude == 'quat':
        pass  # uses the logged quaternion of each pose
    elif a.cmd == 'plans' and a.attitude == 'quat':
        raise SystemExit('plans have no logged attitude: use ground or flat')
    {'plans': cmd_plans, 'validate': cmd_validate}[a.cmd](a)


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Plan drivable test paths on a cost map: Dijkstra on predicted roughness, with obstacles from the survey depth
and a no-go line (the roadside fence) blocked. Writes waypoints for drive_straight_capture.py --waypoints.

Why: the cost map (scripts/build_costmap.py) predicts roughness only; like the paper's, it has no obstacle layer,
so its paths can cross trees or the fence. Before driving a path, cells are blocked when
  * the survey depth shows an object: higher than --tall above the local ground, or higher than --sharp on a
    surface steeper than --steep (ml.costmap.costmap.obstacle_cells); every frame that sees the cell must agree
    (an image-edge artefact shows in one frame only); grown by --inflate (robot half-size + tracking margin).
    Cells inside --driven-area are never obstacles: the robot already drove there (the track's rocks are
    roughness, not obstacles);
  * they lie south of the fence line + --fence-margin (the track's lane-start rule);
  * the cost map or the depth has no data there.
Planning cost = predicted label (as in build_costmap.py); edge = length * (w + mean cell cost).
  --normalise-cost: cost = (prediction - train min) / (train max - train min), the model's own [0, 1] sigmoid scale
  (min/max from <costmap_dir>/patches.json train_config.normalization), so different metrics plan on the same scale
  against the same distance weight (E4, paper Fig. 5).
Paths: 'straight' (start-goal line), 'planned' (Dijkstra on the cost) and 'shortest' (Dijkstra on distance only,
avoiding the same obstacle / no-go / no-data cells: the shortest FEASIBLE path, the E4 baseline).

Inputs : <costmap_dir>/costmap.npz (from build_costmap.py), the same survey frames (.png name; .json and .depth.npy
         beside it), start/goal (E, N).
Outputs: <out>/drive_plan.json (straight and planned paths: waypoints in E,N and in AirSim NED, length, predicted
         cost, length per surface, blocked cells crossed), <out>/obstacles.npz, <out>/drive_plan.png.
Interpreter: .venv-terrain (numpy, PIL, matplotlib; no torch).
"""
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ml.costmap.costmap import (Grid, combine_frames, depth_heights, dijkstra, inflate, obstacle_cells,  # noqa: E402
                                path_label_fractions, path_profile, straight_path)

from ml.costmap.feasibility import validate_path_feasibility


def waypoints(grid, path, spacing_m):
    """Every ~spacing_m along a cell path, plus the last cell; returns [[E, N], ...]."""
    xy = np.array([grid.xy_of(p) for p in path])
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(xy, axis=0).T))]
    keep = [0]
    for i in range(1, len(xy)):
        if s[i] - s[keep[-1]] >= spacing_m:
            keep.append(i)
    if keep[-1] != len(xy) - 1:
        keep.append(len(xy) - 1)
    return xy[keep].round(3).tolist(), float(s[-1])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--costmap-dir', required=True, type=Path)
    ap.add_argument('--frames', required=True, nargs='+', type=Path)
    ap.add_argument('--out', required=True, type=Path)
    ap.add_argument('--start', type=float, nargs=2, required=True, metavar=('E', 'N'))
    ap.add_argument('--goal', type=float, nargs=2, required=True, metavar=('E', 'N'))
    ap.add_argument('--distance-weight', type=float, default=0.1)
    ap.add_argument('--depth-hfov', type=float, default=90.0, help='DepthPlanar FOV (AirSim default; verified '
                    'in results/20260930_costmap_drive_test/depth_alignment_check.png)')
    ap.add_argument('--tall', type=float, default=1.0, help='obstacle if higher than this (m)')
    ap.add_argument('--sharp', type=float, default=0.4, help='... or higher than this (m) and steeper than --steep')
    ap.add_argument('--steep', type=float, default=1.0, help='surface gradient (m/m); 1.0 = 45 deg')
    ap.add_argument('--inflate', type=float, default=1.5)
    ap.add_argument('--driven-area', type=float, nargs=4, default=[2., 14., 15., 43.], metavar=('E0', 'E1', 'N0', 'N1'),
                    help='never an obstacle (already driven; default: the test track strips and gaps)')
    ap.add_argument('--fence', type=float, nargs=3, default=[7.5, -0.8085, 9.1], metavar=('N0', 'SLOPE', 'E0'),
                    help='fence line N = N0 + SLOPE * (E - E0) (scripts/build_test_track.py:68)')
    ap.add_argument('--fence-margin', type=float, default=2.5)
    ap.add_argument('--no-fence', action='store_true', help='do not apply the Region A --fence line')
    ap.add_argument('--no-go', nargs=4, action='append', default=[], metavar=('N0', 'SLOPE', 'E0', 'SIDE'),
                    help='extra no-go line N = N0 + SLOPE * (E - E0); SIDE north|south = the side that is blocked '
                         '(plus --fence-margin). Repeatable. 2026-10-02: second test location (fences north and west)')
    ap.add_argument('--waypoint-spacing', type=float, default=1.0)
    ap.add_argument('--normalise-cost', action='store_true', help='plan on the min-max normalised prediction [0, 1]')
    a = ap.parse_args()

    z = np.load(a.costmap_dir / 'costmap.npz', allow_pickle=False)
    x0, y0, cell, rows, cols = z['grid']
    grid = Grid(x0, y0, x0 + cols * cell, y0 + rows * cell, cell)
    assert grid.shape == z['mean'].shape
    per_frame = []
    for p in a.frames:
        meta = json.loads(p.with_suffix('.json').read_text())
        n0, e0 = meta['drone_husky_frame_ned'][:2]
        e, n, h, s = depth_heights(np.load(p.with_suffix('.depth.npy')), (e0, n0), math.radians(meta['yaw_deg']),
                                   a.depth_hfov)
        per_frame.append(obstacle_cells(grid, e, n, h, s, a.tall, a.sharp, a.steep))
    raw, seen = combine_frames(per_frame)
    gx, gy = grid.centres()
    driven = (gx >= a.driven_area[0]) & (gx <= a.driven_area[1]) & (gy >= a.driven_area[2]) & (gy <= a.driven_area[3])
    obstacles = inflate(raw & ~driven, grid.cell, a.inflate) & ~driven
    fence = np.zeros_like(gx, dtype=bool) if a.no_fence else gy < a.fence[0] + a.fence[1] * (gx - a.fence[2]) + a.fence_margin
    for n0, slope, e0, side in a.no_go:
        line = float(n0) + float(slope) * (gx - float(e0))
        if side not in ('north', 'south'):
            raise SystemExit(f'--no-go SIDE must be north or south, got {side!r}')
        fence |= (gy > line - a.fence_margin) if side == 'north' else (gy < line + a.fence_margin)
    unknown = ~np.isfinite(z['mean']) | ~seen
    blocked = obstacles | fence | unknown
    pred = z['mean']
    if a.normalise_cost:
        norm = json.loads((a.costmap_dir / 'patches.json').read_text())['train_config']['normalization']
        pred = (pred - norm['min']) / (norm['max'] - norm['min'])
    cost = np.where(blocked, np.nan, pred)
    start, goal = grid.cell_of(a.start), grid.cell_of(a.goal)
    for name, c in (('start', start), ('goal', goal)):
        why = [k for k, m in (('obstacle', obstacles), ('fence', fence), ('unknown', unknown)) if m[c]]
        if why:
            raise SystemExit(f'{name} {grid.xy_of(c)} is blocked: {why}')
    a.out.mkdir(parents=True, exist_ok=False)
    np.savez_compressed(a.out / 'obstacles.npz', obstacles=obstacles, raw=raw, seen=seen, driven=driven, fence=fence, unknown=unknown,
                        grid=z['grid'])
    surface = z['surface']
    plan = {'costmap_dir': str(a.costmap_dir), 'frames': [str(p) for p in a.frames], 'settings': {
                k: getattr(a, k) for k in ('start', 'goal', 'distance_weight', 'depth_hfov', 'tall', 'sharp', 'steep',
                                           'inflate', 'driven_area', 'fence', 'fence_margin', 'no_fence', 'no_go', 'waypoint_spacing',
                                           'normalise_cost')},
            'blocked_cells': {'obstacle': int(obstacles.sum()), 'fence': int(fence.sum()), 'unknown': int(unknown.sum()),
                              'total': int(blocked.sum()), 'of': int(blocked.size)},
            'frame_note': 'E,N = AirSim NED y,x of the session (Husky frame); ned = [N, E]', 'paths': {}}
    paths = {'straight': straight_path(start, goal),
             'planned': dijkstra(cost, start, goal, grid.cell, a.distance_weight)[0],
             'shortest': dijkstra(np.where(blocked, np.nan, 0.0), start, goal, grid.cell, 1.0)[0]}
    rejected = {}
    for name, path in paths.items():
        gate = validate_path_feasibility(path, cost, blocked=blocked, expected_start=start, expected_goal=goal)
        if not gate.is_feasible:
            rejected[name] = gate.as_dict()
            continue
        wp, length = waypoints(grid, path, a.waypoint_spacing)
        crossed = {k: int(sum(bool(m[p]) for p in path)) for k, m in
                   (('obstacle', obstacles), ('fence', fence), ('unknown', unknown))}
        rec = {'length_m': round(length, 2), 'waypoints_en': wp, 'waypoints_ned': [[n, e] for e, n in wp],
               'length_by_region_m': {k: round(v, 2) for k, v in path_label_fractions(path, surface, grid.cell).items()},
               'blocked_cells_crossed': crossed}
        if not unknown[tuple(np.array(path).T)].any():
            rec['predicted'] = path_profile(path, z['mean'], grid.cell)
            if a.normalise_cost:
                rec['predicted_normalised'] = path_profile(path, pred, grid.cell)
        plan['paths'][name] = rec
    plan['rejected_paths'] = rejected
    plan['navigation_authorized'] = False
    (a.out / 'drive_plan.json').write_text(json.dumps(plan, indent=1))
    print(json.dumps({'blocked': plan['blocked_cells'], 'paths': {k: {kk: v[kk] for kk in
          ('length_m', 'length_by_region_m', 'blocked_cells_crossed')} for k, v in plan['paths'].items()}}, indent=1))

    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(6.5, 8))
    ax.imshow(np.ma.masked_invalid(z['mean']), origin='lower', extent=grid.extent(), cmap='magma', vmin=0, vmax=1.6)
    over = np.zeros(grid.shape + (4,)); over[obstacles] = [0, 1, 1, .55]; over[fence] = [1, 1, 1, .45]
    ax.imshow(over, origin='lower', extent=grid.extent())
    for name, st in (('straight', 'w--'), ('planned', 'c-'), ('shortest', 'y:')):
        if name not in plan['paths']:
            continue
        wp = np.array(plan['paths'][name]['waypoints_en'])
        ax.plot(wp[:, 0], wp[:, 1], st, lw=2.2, label=f"{name} ({plan['paths'][name]['length_m']:.1f} m)")
    ax.plot(*a.start, 'o', c='lime', ms=8, mec='k'); ax.plot(*a.goal, '*', c='yellow', ms=14, mec='k')
    ax.set_xlabel('East (m)'); ax.set_ylabel('North (m)'); ax.legend(loc='lower right', fontsize=8)
    ax.set_title(f'Drive plan on {a.costmap_dir.parent.name}/{a.costmap_dir.name} map\ncyan = obstacles (+{a.inflate} m '
                 f'margin), white = fence zone', fontsize=9)
    fig.savefig(a.out / 'drive_plan.png', dpi=130, bbox_inches='tight')


if __name__ == '__main__':
    main()

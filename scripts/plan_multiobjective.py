#!/usr/bin/env python3
"""Multi-objective global planner, offline (Step 6 of docs/plans/TRAJECTORY_OUTCOME_PLAN_2026-10-01.md).
Library: ml/costmap/multiobjective.py. Does not change scripts/plan_drive_paths.py; reuses its obstacle rules.

Sub-commands
  reproduce  For existing drive_plan.json files (from plan_drive_paths.py): rebuild the layers from the same cost map,
             frames and settings, plan with the special-case weights (w_T = distance_weight with v_ref = 1 and r = 1,
             w_M = 1, all others 0) and compare the planned path cell by cell, its waypoints and its length.
  sweep      Weight sweep on one or more cost maps -> candidate paths, their predicted outcomes, the Pareto front
             (length vs predicted integral of Mz vs clearance) and a candidate re-ranking with discovered area.

Layers built here (all on the cost-map grid, 0.25 m):
  vibration   predicted Mz (<costmap_dir>/costmap.npz 'mean')
  blocked     obstacles (survey depth, ml.costmap.costmap.obstacle_cells, frames agree, inflated by --inflate, driven
              area exempt) | fence / no-go zone | unknown — identical to plan_drive_paths.py
  clearance   distance to the nearest raw obstacle cell (driven area exempt), m
  tilt        GEOMETRIC STAND-IN: slope of the ground surface from the survey depth (depth minus objects narrower than
              8 m), box mean over 1 m; not the learned tilt head, not validated against measured tilt
  speed ratio 1 everywhere (no speed-ratio predictor yet)
  energy      PLACEHOLDER uniform 1 per metre (no validated energy-per-metre layer); weight 0 in the sweep
  area        GeometryPredictor (--area): 'raycast' = ml/trajectory/geometry.py ray-cast on the survey height map
              (Agent A; not yet validated), or 'standin' = labelled disc footprint, no occlusion
Interpreter: .venv-terrain (numpy, scipy, matplotlib; no torch, no GPU).
"""
if __package__:
    from .field.output_safety import guard_outputs, add_overwrite_argument
else:
    try:
        from field.output_safety import guard_outputs, add_overwrite_argument
    except ModuleNotFoundError:  # file-based test imports from the repository root
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument

import argparse
import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / 'scripts'))
from ml.costmap.costmap import Grid, combine_frames, depth_heights, dijkstra, inflate, obstacle_cells  # noqa: E402
from ml.costmap import multiobjective as mo  # noqa: E402
from plan_drive_paths import waypoints  # noqa: E402  (same waypoint thinning as the driven plans)

DEFAULT_FRAMES = [f'results/20260926_test_track_heldout/frames/heldout_N{n}_E{e}_20m.png'
                  for n in (19, 29, 39) for e in (5, 8)]


def ground_elevation_points(depth, meta, hfov_deg):
    """World (E, N) and ground elevation (m, up, Husky-frame origin) of every valid depth pixel: camera height minus
    planar depth minus the height of objects narrower than the 8 m ground window (depth_heights)."""
    d = np.asarray(depth, float)
    n0, e0, z_ned = meta['drone_husky_frame_ned'][:3]
    e, n, h, _ = depth_heights(d, (e0, n0), math.radians(meta['yaw_deg']), hfov_deg)
    ok = np.isfinite(d) & (d > 0) & (d < 1e4)          # the same mask depth_heights applies
    return e, n, (-z_ned) - d[ok] - h


def build_layers(costmap_dir, frames, settings, cell_override=None):
    """Rebuild every layer for one cost map. settings: the plan_drive_paths settings dict."""
    z = np.load(Path(costmap_dir) / 'costmap.npz', allow_pickle=False)
    x0, y0, cell, rows, cols = z['grid']
    grid = Grid(x0, y0, x0 + cols * cell, y0 + rows * cell, cell)
    per_frame, el_sum, el_n = [], np.zeros(grid.shape), np.zeros(grid.shape)
    for p in map(Path, frames):
        meta = json.loads(p.with_suffix('.json').read_text())
        n0, e0 = meta['drone_husky_frame_ned'][:2]
        depth = np.load(p.with_suffix('.depth.npy'))
        e, n, h, s = depth_heights(depth, (e0, n0), math.radians(meta['yaw_deg']), settings['depth_hfov'])
        per_frame.append(obstacle_cells(grid, e, n, h, s, settings['tall'], settings['sharp'], settings['steep']))
        ge, gn, gz = ground_elevation_points(depth, meta, settings['depth_hfov'])
        c = np.floor((ge - grid.x0) / grid.cell).astype(int); r = np.floor((gn - grid.y0) / grid.cell).astype(int)
        k = (r >= 0) & (r < grid.rows) & (c >= 0) & (c < grid.cols)
        fs, fn = np.zeros(grid.shape), np.zeros(grid.shape)
        np.add.at(fs, (r[k], c[k]), gz[k]); np.add.at(fn, (r[k], c[k]), 1)
        with np.errstate(invalid='ignore'):
            fm = fs / np.maximum(fn, 1)
        el_sum += np.where(fn > 0, fm, 0); el_n += fn > 0     # mean over frames of the per-frame cell means
    raw, seen = combine_frames(per_frame)
    gx, gy = grid.centres()
    da = settings['driven_area']
    driven = (gx >= da[0]) & (gx <= da[1]) & (gy >= da[2]) & (gy <= da[3])
    obstacles = inflate(raw & ~driven, grid.cell, settings['inflate']) & ~driven
    fe = settings['fence']
    fence = (np.zeros_like(gx, dtype=bool) if settings.get('no_fence') else
             gy < fe[0] + fe[1] * (gx - fe[2]) + settings['fence_margin'])
    for n0, slope, e0, side in settings.get('no_go', []):
        line = float(n0) + float(slope) * (gx - float(e0))
        fence |= (gy > line - settings['fence_margin']) if side == 'north' else (gy < line + settings['fence_margin'])
    unknown = ~np.isfinite(z['mean']) | ~seen
    blocked = obstacles | fence | unknown
    elevation = np.where(el_n > 0, el_sum / np.maximum(el_n, 1), np.nan)
    tilt = mo.tilt_from_elevation(elevation, grid.cell, 1.0)
    layers = mo.CostLayers(
        cell_m=grid.cell, vibration=z['mean'], blocked=blocked, v_ref=1.0,
        clearance_m=mo.clearance_map(raw, grid.cell, exempt=driven),
        tilt_deg=tilt,  # unknown survey tilt remains unknown; never fabricate flat ground
        labels={'vibration': f'predicted Mz, {costmap_dir}/costmap.npz',
                'blocked': f"obstacles (survey depth, inflate {settings['inflate']} m, driven area exempt) | fence | unknown",
                'clearance_m': 'distance to nearest raw survey-depth obstacle cell (driven area exempt)',
                'tilt_deg': 'GEOMETRIC STAND-IN: survey-depth ground slope, 1 m box mean; not validated',
                'speed_ratio': 'default 1 (no speed-ratio predictor yet)', 'energy_per_m': mo.PLACEHOLDER_ENERGY})
    extra = dict(grid=grid, obstacles=obstacles, raw=raw, seen=seen, driven=driven, fence=fence, unknown=unknown,
                 elevation=elevation, surface=z['surface'])
    return layers, extra


class RaycastGeometry:
    """Adapter to ml/trajectory/geometry.py (Agent A, 2026-10-06; in progress, NOT validated against measured LiDAR at
    the time of this run): survey height map -> poses every pose_step_m along the path -> path_geometry (16-channel
    ray-cast, area = 0.5 m cells with a return within 15 m, union along the path). Returns area_m2 and d_min_m."""
    stand_in = False

    def __init__(self, frames, hfov_deg, pose_step_m=1.0):
        from ml.trajectory import geometry as G
        self.G = G
        fr = [(np.load(Path(p).with_suffix('.depth.npy')), json.loads(Path(p).with_suffix('.json').read_text())) for p in frames]
        husky = sorted({(round(m['husky_ned'][1], 2), round(m['husky_ned'][0], 2)) for _, m in fr if 'husky_ned' in m})
        self.hmap = G.survey_height_map(fr, hfov_deg=hfov_deg, mask_xy=husky)   # parked Husky masked (Agent A WORKLOG)
        self.step = pose_step_m; self._cache = {}
        self.name = (f'ml.trajectory.geometry ray-cast (SIM_HUSKY_LIDAR, poses every {pose_step_m:g} m, parked Husky '
                     f'masked at {husky}); predictor not yet validated')

    def predict(self, path_xy):
        key = np.asarray(path_xy, float).round(4).tobytes()
        if key not in self._cache:
            self._cache[key] = self._predict(path_xy)
        return dict(self._cache[key])

    def _predict(self, path_xy):
        e, n, yaw, s = self.G.resample_path(path_xy, self.step)
        out = self.G.path_geometry(self.hmap, {'e': e, 'n': n, 'yaw': yaw, 's': s}, self.G.SIM_HUSKY_LIDAR)['path']
        r = {'area_m2': out['area_m2']}
        if out['d_min_sim_m'] is not None:
            r['d_min_m'] = out['d_min_sim_m']
        return r


def load_geometry(kind, grid, observable, radius_m, frames=None, hfov_deg=90.0):
    """'raycast' = Agent A's ml/trajectory/geometry.py via RaycastGeometry; 'standin' = the labelled disc stand-in."""
    if kind == 'raycast':
        return RaycastGeometry(frames, hfov_deg)
    return mo.DiscFootprintStandIn(grid, observable, radius_m)


def special_case(distance_weight):
    return mo.Weights(w_T=distance_weight, w_M=1.0)


def _ref_cost(path, layers, st):
    """Cost of a cell path under the existing planner's edge cost: step * (distance_weight + mean Mz)."""
    return sum(layers.cell_m * math.hypot(b[0] - a[0], b[1] - a[1]) *
               (st['distance_weight'] + 0.5 * (layers.vibration[a] + layers.vibration[b])) for a, b in zip(path[:-1], path[1:]))


def cmd_reproduce(a):
    report = []
    for pj in a.plans:
        old = json.loads(Path(pj).read_text())
        st = old['settings']
        layers, ex = build_layers(old['costmap_dir'], old['frames'], st)
        grid = ex['grid']
        saved = np.load(Path(pj).parent / 'obstacles.npz')
        same_masks = {k: bool(np.array_equal(saved[k], ex[k])) for k in ('obstacles', 'fence', 'unknown', 'raw', 'seen')}
        start, goal = grid.cell_of(st['start']), grid.cell_of(st['goal'])
        rows = {}
        # the existing planner, called directly (ml.costmap.costmap.dijkstra, as plan_drive_paths.py does)
        old_path, old_cost = dijkstra(np.where(layers.blocked, np.nan, layers.vibration), start, goal, grid.cell,
                                      st['distance_weight'])
        for algo in ('dijkstra', 'astar'):
            path, cost = mo.plan(layers, special_case(st['distance_weight']), mo.Safety(), start, goal, astar=algo == 'astar')
            wp, length = waypoints(grid, path, st['waypoint_spacing'])
            ref = old['paths']['planned']
            rows[algo] = {'length_m': round(length, 2), 'ref_length_m': ref['length_m'], 'cost': cost,
                          'ref_cost_costmap_dijkstra': old_cost, 'cells_identical_to_costmap_dijkstra': path == old_path,
                          'waypoints_identical': wp == ref['waypoints_en']}
        # the same with time in physical units: v_ref = 0.9 m/s and w_T = distance_weight * 0.9
        layers.v_ref = 0.9
        path, _ = mo.plan(layers, mo.Weights(w_T=st['distance_weight'] * 0.9, w_M=1.0), mo.Safety(), start, goal)
        wp, length = waypoints(grid, path, st['waypoint_spacing'])
        rows['dijkstra_vref0.9'] = {'length_m': round(length, 2), 'waypoints_identical': wp == old['paths']['planned']['waypoints_en'],
                                    'cells_identical_to_costmap_dijkstra': path == old_path,
                                    'reference_cost_of_this_path_minus_optimum': _ref_cost(path, layers, st) - old_cost}
        report.append({'plan': pj, 'costmap_dir': old['costmap_dir'], 'inflate': st['inflate'],
                       'layer_masks_identical_to_saved': same_masks, 'results': rows})
        print(json.dumps(report[-1]))
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / 'reproduction.json').write_text(json.dumps(report, indent=1))
    # Dijkstra must be identical cell by cell; A* must reach the same optimal cost (it may break equal-cost ties
    # differently, so its cell sequence is reported, not required)
    ok = all(r['results']['dijkstra']['cells_identical_to_costmap_dijkstra'] and r['results']['dijkstra']['waypoints_identical']
             and abs(r['results']['dijkstra_vref0.9']['reference_cost_of_this_path_minus_optimum']) < 1e-9
             and abs(r['results']['astar']['cost'] - r['results']['astar']['ref_cost_costmap_dijkstra']) < 1e-9
             and all(r['layer_masks_identical_to_saved'].values()) for r in report)
    print('REPRODUCED: Dijkstra cell-identical, A* and v_ref=0.9 variant equal optimal cost' if ok else 'MISMATCH'); return 0 if ok else 1


def cmd_sweep(a):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    base_plan = json.loads(Path(a.settings_from).read_text())
    st = dict(base_plan['settings']); st['inflate'] = a.inflate
    safety = mo.Safety(d_safe_m=a.d_safe, theta_tip_deg=a.theta_tip, rho=a.rho)
    a.out.mkdir(parents=True, exist_ok=True)
    allrows, maps, cell_paths = [], {}, {}
    for cm in a.costmaps:
        model = Path(cm).name
        layers, ex = build_layers(cm, base_plan['frames'], st)
        grid = ex['grid']; maps[model] = (layers, ex, None)
        start, goal = grid.cell_of(st['start']), grid.cell_of(st['goal'])
        geometry = load_geometry(a.area, grid, ~ex['unknown'], a.area_radius, base_plan['frames'], st['depth_hfov'])
        settings = [mo.Weights(w_T=a.w_t, w_M=wm, lam1=l1, lam2=a.lam2)
                    for wm, l1 in itertools.product(a.w_m, a.lam1)]
        cands = mo.candidate_paths(layers, safety, start, goal, settings, n_diverse=a.n_diverse,
                                   base_weights=mo.Weights(w_T=a.w_t, w_M=1.0))
        gen = {}
        for i, w in enumerate(settings):
            gen.setdefault(tuple(mo.plan(layers, w, safety, start, goal)[0]), []).append(w.as_dict())
        for tag, path in cands:
            s = mo.score_path(path, layers, mo.Weights(w_T=a.w_t, w_M=1.0), safety, geometry, grid)
            wp, _ = waypoints(grid, path, 1.0)
            cell_paths[(model, tag)] = path
            maps[model] = (layers, ex, geometry)
            allrows.append({'model': model, 'tag': tag, 'generated_by': gen.get(tuple(path), 'diverse alternative'),
                            **{k: v for k, v in s.items() if k != 'J'}, 'waypoints_en': wp})
    for model in maps:
        rows = [r for r in allrows if r['model'] == model]
        pts = np.array([[r['length_m'], r['mz_integral'], r['d_min_m']] for r in rows])
        front = mo.pareto_mask(pts, ['min', 'min', 'max'])
        for r, f in zip(rows, front):
            r['pareto'] = bool(f)
    # re-ranking by the full objective, for a few mission presets (the weights are the mission's choice)
    presets = {'vibration_first': mo.Weights(w_T=0.1, w_M=1.0, lam1=5.0),
               'fast': mo.Weights(w_T=1.0, w_M=0.1, lam1=5.0),
               'explore': mo.Weights(w_T=0.1, w_M=1.0, w_A=0.02, lam1=5.0),
               'explore_strong': mo.Weights(w_T=0.1, w_M=1.0, w_A=0.1, lam1=5.0)}
    rerank = {}
    for model, (layers, ex, geometry) in maps.items():
        grid = ex['grid']
        cands = [(r['tag'], cell_paths[(model, r['tag'])]) for r in allrows if r['model'] == model]
        rerank[model] = {}
        for name, w in presets.items():
            ranked = mo.rerank(cands, layers, w, safety, geometry, grid)
            rerank[model][name] = {'weights': w.as_dict(), 'chosen': ranked[0]['tag'],
                                   'ranking': [{k: v for k, v in s.items() if k != 'path'} for s in ranked]}
        rerank[model]['area_source'] = geometry.name
    meta = {'costmaps': a.costmaps, 'frames': base_plan['frames'], 'settings': st, 'safety': safety.as_dict(),
            'w_T': a.w_t, 'w_M_grid': a.w_m, 'lam1_grid': a.lam1, 'lam2': a.lam2, 'n_diverse': a.n_diverse,
            'area_radius_m': a.area_radius, 'area_predictor': a.area,
            'layer_labels': next(iter(maps.values()))[0].labels,
            'note': 'all outcomes are PREDICTED from cost maps / survey geometry, not measured; simulation only'}
    (a.out / 'sweep.json').write_text(json.dumps({'meta': meta, 'candidates': allrows, 'rerank': rerank}, indent=1))
    _figures(a, maps, allrows, st, safety)
    _print_summary(allrows, rerank)


def _figures(a, maps, rows, st, safety):
    import matplotlib.pyplot as plt
    models = list(maps)
    fig, axes = plt.subplots(1, len(models), figsize=(5.2 * len(models), 4.4), squeeze=False)
    for ax, model in zip(axes[0], models):
        rr = [r for r in rows if r['model'] == model]
        L = np.array([r['length_m'] for r in rr]); M = np.array([r['mz_integral'] for r in rr])
        D = np.array([r['d_min_m'] for r in rr]); P = np.array([r['pareto'] for r in rr])
        sc = ax.scatter(L, M, c=D, cmap='viridis', s=np.where(P, 70, 25), edgecolors=np.where(P, 'k', 'none'),
                        vmin=min(D.min(), st['inflate']), vmax=max(D.max(), safety.d_safe_m + 1))
        o = np.argsort(L[P]); ax.plot(L[P][o], M[P][o], 'k:', lw=0.8)
        ax.set_xlabel('path length (m)'); ax.set_ylabel('predicted ∫ Mz ds (Mz × m)')
        ax.set_title(f'{model}: {len(rr)} candidates, {P.sum()} Pareto-optimal', fontsize=9)
        plt.colorbar(sc, ax=ax, label='min clearance d_min (m)')
    fig.suptitle('Multi-objective planner, held-out track (simulation): PREDICTED outcomes; black edge = Pareto front '
                 '(length ↓, ∫Mz ↓, d_min ↑)', fontsize=9)
    fig.tight_layout(); fig.savefig(a.out / 'pareto_front.png', dpi=140); plt.close(fig)

    fig, axes = plt.subplots(1, len(models), figsize=(4.4 * len(models), 6.6), squeeze=False)
    for ax, model in zip(axes[0], models):
        layers, ex, _ = maps[model]; grid = ex['grid']
        ax.imshow(np.ma.masked_invalid(layers.vibration), origin='lower', extent=grid.extent(), cmap='magma', vmin=0, vmax=1.6)
        over = np.zeros(grid.shape + (4,)); over[ex['obstacles']] = [0, 1, 1, .5]; over[ex['fence']] = [1, 1, 1, .4]
        ax.imshow(over, origin='lower', extent=grid.extent())
        rr = [r for r in rows if r['model'] == model and r['pareto']]
        cm = plt.get_cmap('viridis')
        for i, r in enumerate(sorted(rr, key=lambda r: r['length_m'])):
            wp = np.array(r['waypoints_en'])
            ax.plot(wp[:, 0], wp[:, 1], '-', c=cm(i / max(1, len(rr) - 1)), lw=1.6,
                    label=f"{r['length_m']:.1f} m, ∫Mz {r['mz_integral']:.1f}, d {r['d_min_m']:.1f}")
        ax.plot(*st['start'], 'o', c='lime', ms=7, mec='k'); ax.plot(*st['goal'], '*', c='yellow', ms=12, mec='k')
        ax.set_title(f'{model}: Pareto-optimal paths', fontsize=9); ax.legend(fontsize=6, loc='lower right')
        ax.set_xlabel('East (m)'); ax.set_ylabel('North (m)')
    fig.tight_layout(); fig.savefig(a.out / 'pareto_paths.png', dpi=130); plt.close(fig)

    layers, ex, _ = next(iter(maps.values())); grid = ex['grid']
    fig, axes = plt.subplots(1, 3, figsize=(12, 6))
    for ax, (m, title, kw) in zip(axes, [
            (np.where(ex['unknown'], np.nan, layers.clearance_m), 'clearance to nearest obstacle (m)', dict(cmap='viridis', vmax=10)),
            (np.where(ex['unknown'], np.nan, layers.tilt_deg), 'tilt STAND-IN: survey-depth ground slope (deg)', dict(cmap='inferno', vmax=15)),
            (np.where(layers.blocked, 1.0, np.nan), f"blocked (obstacles +{st['inflate']} m, fence, unknown)", dict(cmap='Greys', vmin=0, vmax=1))]):
        im = ax.imshow(np.ma.masked_invalid(m), origin='lower', extent=grid.extent(), **kw)
        ax.set_title(title, fontsize=8); plt.colorbar(im, ax=ax, fraction=0.046)
    fig.tight_layout(); fig.savefig(a.out / 'layers.png', dpi=120); plt.close(fig)


def _print_summary(rows, rerank):
    for r in rows:
        if r['pareto']:
            print(f"{r['model']:9s} {r['tag']:9s} L={r['length_m']:6.2f} ∫Mz={r['mz_integral']:6.2f} "
                  f"mean={r['mz_mean']:.3f} d_min={r['d_min_m']:.2f} tilt={r['tilt_max_deg']:.1f} A={r.get('area_m2', 0):.0f}")
    for model, d in rerank.items():
        print(model, {k: v['chosen'] for k, v in d.items() if k != 'area_source'}, d['area_source'])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    r = sub.add_parser('reproduce'); r.add_argument('--plans', nargs='+', required=True); r.add_argument('--out', type=Path, required=True)
    s = sub.add_parser('sweep')
    s.add_argument('--costmaps', nargs='+', required=True)
    s.add_argument('--settings-from', required=True, help='a drive_plan.json whose settings/frames/start/goal are used')
    s.add_argument('--out', type=Path, required=True)
    s.add_argument('--inflate', type=float, default=1.0, help='hard obstacle margin (m) for the sweep')
    s.add_argument('--d-safe', type=float, default=2.5)
    s.add_argument('--theta-tip', type=float, default=40.0, help='static tip angle (deg): user setting 2026-10-12, real value UNKNOWN')
    s.add_argument('--rho', type=float, default=0.5)
    s.add_argument('--w-t', type=float, default=0.1)
    s.add_argument('--w-m', type=float, nargs='+', default=[0.0, 0.03, 0.1, 0.3, 1.0, 3.0, 10.0])
    s.add_argument('--lam1', type=float, nargs='+', default=[0.0, 0.1, 0.3, 1.0, 3.0])
    s.add_argument('--lam2', type=float, default=1.0)
    s.add_argument('--n-diverse', type=int, default=4)
    s.add_argument('--area-radius', type=float, default=10.0, help='stand-in sensor radius (m)')
    s.add_argument('--area', choices=['standin', 'raycast'], default='standin',
                   help="discovered-area predictor: 'raycast' = ml/trajectory/geometry.py (Agent A), 'standin' = disc")
    add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs([a.out], overwrite=a.overwrite)
    return cmd_reproduce(a) if a.cmd == 'reproduce' else cmd_sweep(a)


if __name__ == '__main__':
    sys.exit(main())

#!/usr/bin/env python3
"""Predicted-vibration cost map along a REAL drone-surveyed corridor + least-cost vs shortest routes (offline only).

1. Frames: build_odom_mosaic.frame_mappings (frames whose robot detection passed the per-frame check), every --every.
2. Patches: centres on a --stride grid (odometry m), each cut from a frame where it lies between --min-dist (robot
   body never in the patch) and --max-dist (alignment stays accurate) from the robot, with exactly the training
   geometry (1.5 m, --pixels px, bilinear remap from the work-resolution frame), at 4 headings (top = 0/90/180/270°;
   the robot drove all directions). Predictions of a trained paper-format checkpoint (scripts/paper_final_train.py)
   are averaged over headings and frames per centre.
3. Cost grid (--cell m): mean of the patch predictions covering each cell; cells never covered are impassable.
4. Routes between --start and --goal (odometry m; default: first and last driven point): shortest (distance only)
   and least predicted cost (Dijkstra, ml/costmap). Their predicted cost and length are reported. The predicted cost of
   a route that leaves the driven path is NOT measured: only the trained model's cross-validated error says how much
   to trust it.
5. Export: offline local-odometry waypoints only; no endpoint snapping. Global export is blocked while
   registration is global_unverified. Local frame identity does not certify physical alignment or safety.

Usage: real_costmap_routes.py --video V --telemetry CSV --track NPZ --clock JSON --odom TABLE --check CSV --gps CSV
       --model resnet18 --checkpoint model.pt --out DIR [--mosaic NPZ]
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
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from build_odom_mosaic import frame_mappings  # noqa: E402
from build_outdoor_patch_labels import read_table  # noqa: E402
from cut_drone_patches import fit_similarity  # noqa: E402
from ml.costmap.feasibility import exact_cell, validate_path_feasibility, require_global_registration, route_record
from ml.costmap.costmap import dijkstra  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for k in ('video', 'telemetry', 'track', 'clock', 'odom', 'check', 'gps', 'model', 'checkpoint', 'out'):
        ap.add_argument('--' + k, required=True)
    ap.add_argument('--mosaic', default=None); ap.add_argument('--every', type=int, default=24)
    ap.add_argument('--stride', type=float, default=0.5); ap.add_argument('--cell', type=float, default=0.25)
    ap.add_argument('--patch-m', type=float, default=1.5); ap.add_argument('--pixels', type=int, default=128)
    ap.add_argument('--min-dist', type=float, default=1.6); ap.add_argument('--max-dist', type=float, default=4.0)
    ap.add_argument('--work-width', type=int, default=1280); ap.add_argument('--win', type=float, default=2.0)
    ap.add_argument('--start', type=float, nargs=2, default=None); ap.add_argument('--goal', type=float, nargs=2, default=None)
    ap.add_argument('--distance-weight', type=float, default=0.2, help='added per metre to the cost (keeps routes sane)')
    ap.add_argument('--wp', type=float, default=1.0); ap.add_argument('--device', default='cuda')
    ap.add_argument('--export-global', action='store_true', help='requires validated global registration (unavailable for current data)')
    add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs([a.out], overwrite=a.overwrite)
    if a.export_global:
        require_global_registration('global_unverified')
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    trk = np.load(a.track); tel = np.genfromtxt(a.telemetry, delimiter=',', names=True)
    off = json.load(open(a.clock))['offset_s']; od = read_table(a.odom)
    chk = {int(r['frame']): int(r['flag']) for r in csv.DictReader(open(a.check))}
    maps = frame_mappings(trk, tel, off, od, chk, a.every, a.win, 2590.0)
    tw = float(trk['width']); th = float(trk['height']); sc = a.work_width / tw; W0, H0 = a.work_width, int(round(th * sc))
    print(f'{len(maps)} frames', flush=True)
    from build_costmap import Predictor  # noqa: E402  (scripts/; torch import is slow)
    pred = Predictor(a.model, Path(a.checkpoint), a.device)
    # patch-centre grid limits from the robot track
    rp = np.array([m[4] for m in maps.values()]); lo = rp.min(0) - a.max_dist; hi = rp.max(0) + a.max_dist
    n = a.pixels; axv = (np.arange(n) + 0.5) / n * a.patch_m - a.patch_m / 2
    right, down = np.meshgrid(axv, axv); fwd, left = -down, -right
    sums, cnts = {}, {}
    cap = cv2.VideoCapture(a.video); want = sorted(maps); ws = set(want); pos_v = want[0]
    cap.set(cv2.CAP_PROP_POS_FRAMES, pos_v)
    while pos_v <= want[-1]:
        if not cap.grab():
            break
        if pos_v in ws:
            ok, img = cap.retrieve(); img = cv2.resize(img, (W0, H0), interpolation=cv2.INTER_AREA)
            M, c0, Rri, s, r = maps[pos_v]
            gx = np.arange(np.ceil((r[0] - a.max_dist) / a.stride), np.floor((r[0] + a.max_dist) / a.stride) + 1) * a.stride
            gy = np.arange(np.ceil((r[1] - a.max_dist) / a.stride), np.floor((r[1] + a.max_dist) / a.stride) + 1) * a.stride
            batch, keys = [], []
            for cx in gx:
                for cy in gy:
                    d = np.hypot(cx - r[0], cy - r[1])
                    if not a.min_dist <= d <= a.max_dist:
                        continue
                    for yaw in (0.0, np.pi / 2, np.pi, -np.pi / 2):
                        c, sn = np.cos(yaw), np.sin(yaw)
                        X = cx + c * fwd - sn * left; Y = cy + sn * fwd + c * left
                        rr = (np.c_[X.ravel(), Y.ravel()] - c0) @ M[:, :2].T + M[:, 2]
                        q = np.c_[rr, np.ones(len(rr))] @ Rri.T; uv = q[:, :2] / q[:, 2:3] * sc
                        if uv[:, 0].min() < 2 or uv[:, 1].min() < 2 or uv[:, 0].max() > W0 - 3 or uv[:, 1].max() > H0 - 3:
                            break
                        p = cv2.remap(img, uv[:, 0].reshape(n, n).astype(np.float32), uv[:, 1].reshape(n, n).astype(np.float32), cv2.INTER_LINEAR)
                        batch.append(Image.fromarray(cv2.cvtColor(p, cv2.COLOR_BGR2RGB))); keys.append((round(cx, 3), round(cy, 3)))
            if batch:
                y = pred(batch)
                for k, v in zip(keys, y):
                    sums[k] = sums.get(k, 0.0) + float(v); cnts[k] = cnts.get(k, 0) + 1
        pos_v += 1
    cen = np.array(list(sums)); val = np.array([sums[k] / cnts[k] for k in sums])
    print(f'{len(cen)} patch centres predicted', flush=True)
    # cost grid: mean of covering patches
    gx0, gy0 = cen.min(0) - a.patch_m; gx1, gy1 = cen.max(0) + a.patch_m
    Wc, Hc = int(np.ceil((gx1 - gx0) / a.cell)), int(np.ceil((gy1 - gy0) / a.cell))
    S_ = np.zeros((Hc, Wc)); C_ = np.zeros((Hc, Wc)); h = a.patch_m / 2
    for (cx, cy), v in zip(cen, val):
        c0_, c1_ = int((cx - h - gx0) / a.cell), int(np.ceil((cx + h - gx0) / a.cell))
        r0_, r1_ = int((cy - h - gy0) / a.cell), int(np.ceil((cy + h - gy0) / a.cell))
        S_[r0_:r1_, c0_:c1_] += v; C_[r0_:r1_, c0_:c1_] += 1
    cost = np.where(C_ > 0, S_ / np.maximum(C_, 1), np.nan)
    # routes
    odt = od['t']
    st = np.array(a.start) if a.start else rp[0]; gl = np.array(a.goal) if a.goal else rp[-1]
    s_cell = exact_cell(st, cost.shape, gx0, gy0, a.cell)
    g_cell = exact_cell(gl, cost.shape, gx0, gy0, a.cell)
    flat = np.where(np.isfinite(cost), 0.0, np.nan)
    shortest, _ = dijkstra(flat, s_cell, g_cell, a.cell, distance_weight=1.0)
    least, _ = dijkstra(cost, s_cell, g_cell, a.cell, distance_weight=a.distance_weight)
    def summary(path):
        from ml.costmap.feasibility import require_feasible
        require_feasible(validate_path_feasibility(path, cost, expected_start=s_cell, expected_goal=g_cell))
        P = np.array([[gx0 + (c + 0.5) * a.cell, gy0 + (r + 0.5) * a.cell] for r, c in path])
        L = float(np.hypot(*np.diff(P, axis=0).T).sum()); v = np.array([cost[r, c] for r, c in path])
        seg = np.hypot(*np.diff(P, axis=0).T); integ = float((0.5 * (v[1:] + v[:-1]) * seg).sum())
        return P, dict(length_m=round(L, 2), mean_pred=round(float(integ / max(L, 1e-9)), 4), integral_pred=round(integ, 3))
    Ps, ss = summary(shortest); Pl, sl = summary(least)
    # odometry -> WGS84 via the robot's GNSS track
    g = np.genfromtxt(a.gps, delimiter=',', names=True); lat0, lon0 = float(np.median(g['lat'])), float(np.median(g['lon']))
    kx = 111320 * np.cos(np.radians(lat0)); ky = 110574
    E = (g['lon'] - lon0) * kx; N = (g['lat'] - lat0) * ky
    oxy = np.c_[np.interp(g['t'], odt, od['x']), np.interp(g['t'], odt, od['y'])]
    keep = (g['t'] >= odt[0]) & (g['t'] <= odt[-1])
    Mg, rms_g, refl_g = fit_similarity(oxy[keep] - oxy[keep].mean(0), np.c_[E, N][keep])
    to_ll = lambda P: [(round(lat0 + ((P[i] - oxy[keep].mean(0)) @ Mg[:, :2].T + Mg[:, 2])[1] / ky, 8),
                        round(lon0 + ((P[i] - oxy[keep].mean(0)) @ Mg[:, :2].T + Mg[:, 2])[0] / kx, 8)) for i in range(len(P))]
    def waypoints(P):
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; s_ = np.arange(0, d[-1], a.wp)
        W = np.c_[np.interp(s_, d, P[:, 0]), np.interp(s_, d, P[:, 1])]; W = np.vstack([W, P[-1]])
        return W
    res = dict(navigation_authorized=False, registration_status='local_verified',
               global_registration_status='global_unverified', model=a.model, checkpoint=a.checkpoint, metric=pred.cfg.get('metric'), frames=len(maps), centres=len(cen),
               cell_m=a.cell, start_odom=st.tolist(), goal_odom=gl.tolist(), shortest=ss, least_cost=sl,
               gnss_fit=dict(rms_m=round(float(rms_g), 2), reflected=bool(refl_g), n=int(keep.sum()),
                             note='standalone GNSS diagnostic only; global waypoint export blocked'),
               honesty='Predicted costs only. Off the driven path nothing was measured; trust is bounded by the model\'s '
                       'cross-validated result (it did not beat the surface oracle).')
    for name, P in (('shortest', Ps), ('least_cost', Pl)):
        W = waypoints(P)
        path = shortest if name == 'shortest' else least
        gate = validate_path_feasibility(path, cost, expected_start=s_cell, expected_goal=g_cell,
            registration_status='local_verified', research_fallback='local recorded-frame prediction only; no physical safety layers')
        record = route_record(W.round(3), gate, frame='odometry of this recording (resets when the robot reboots)',
                              registration_status='local_verified')
        record['global_registration_status'] = 'global_unverified'
        json.dump(record, open(out / f'route_{name}.json', 'w'), indent=0)
    np.savez_compressed(out / 'costmap.npz', cost=cost, x0=gx0, y0=gy0, cell=a.cell, centres=cen, values=val)
    json.dump(res, open(out / 'routes_summary.json', 'w'), indent=1)
    # figure: cost over the mosaic (if given), routes
    if a.mosaic:
        m = np.load(a.mosaic); rgb = m['rgb'].copy(); mres = float(m['res']); mx0, my0 = float(m['x0']), float(m['y0'])
        lo_v, hi_v = np.nanpercentile(cost, [5, 95])
        cc = np.clip((cost - lo_v) / max(hi_v - lo_v, 1e-9), 0, 1)
        cm = cv2.applyColorMap((np.nan_to_num(cc) * 255).astype(np.uint8), cv2.COLORMAP_JET)
        Hm, Wm = rgb.shape[:2]; yy, xx = np.mgrid[0:Hm, 0:Wm]
        ci = ((my0 + (yy + 0.5) * mres - gy0) / a.cell).astype(int); cj = ((mx0 + (xx + 0.5) * mres - gx0) / a.cell).astype(int)
        okc = (ci >= 0) & (ci < Hc) & (cj >= 0) & (cj < Wc)
        ov = rgb.copy(); sel = okc.copy(); sel[okc] = np.isfinite(cost[ci[okc], cj[okc]])
        ov[sel] = (0.55 * rgb[sel] + 0.45 * cm[ci[sel], cj[sel]]).astype(np.uint8)
        for P, col in ((Ps, (255, 255, 255)), (Pl, (0, 0, 0))):
            pts = np.c_[(P[:, 0] - mx0) / mres, (P[:, 1] - my0) / mres].astype(np.int32)
            cv2.polylines(ov, [pts], False, col, max(2, int(0.15 / mres)))
        k = max(1, int(round(0.05 / mres)))
        cv2.imwrite(str(out / 'costmap_routes.jpg'), cv2.flip(cv2.resize(ov, (Wm // k, Hm // k), interpolation=cv2.INTER_AREA), 0))
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""C3: LiDAR geometry features per label patch, from scans taken BEFORE the robot reaches the patch (look-ahead),
so they are pre-drive inputs. REAL data (Jackal VLP-16). Light compute (numpy, KD-free bucketing).

Scans (decode_velodyne_scans.py, sensor frame) are placed in the odometry frame with the odometry pose (x, y, yaw) and
the IMU roll/pitch at the scan time. The LiDAR mount is the robot's TF (base_link → lidar3d_0_link: zero offset, level;
NOT physically measured). A constant height offset does not change the features below; an unmeasured mount TILT would
bias the slopes. A scan contributes to a patch when the robot is --la-min…--la-max m from the patch centre and has not
reached it yet (scan time < patch start time).
Per patch (1.5 m square in the robot heading), from all contributing points:
  n_points, n_scans; plane fit z = a + b·fwd + c·left (iteratively trimmed 2.5σ) → slope_along_deg, slope_cross_deg,
  rough_m (inlier residual sd), step_m (p99 − p1 of residuals), obst_m (max residual above the plane), z_range_m
  (p95 − p5 of raw heights).
Usage: lidar_patch_features.py --lidar DIR --tables DIR --labels CSV --out CSV [--la-min 1.5] [--la-max 8]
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
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_outdoor_patch_labels import read_table  # noqa: E402
from front_camera_model import rot  # noqa: E402


def plane_feats(fwd, lft, z):
    m = np.ones(len(z), bool)
    for _ in range(3):
        A = np.c_[np.ones(m.sum()), fwd[m], lft[m]]; c, *_ = np.linalg.lstsq(A, z[m], rcond=None)
        res = z - (c[0] + c[1] * fwd + c[2] * lft); sd = res[m].std()
        m = np.abs(res) < 2.5 * max(sd, 0.005)
        if m.sum() < 20:
            break
    return dict(slope_along_deg=float(np.degrees(np.arctan(c[1]))), slope_cross_deg=float(np.degrees(np.arctan(c[2]))),
                rough_m=float(res[m].std()), step_m=float(np.percentile(res, 99) - np.percentile(res, 1)),
                obst_m=float(res.max()), z_range_m=float(np.percentile(z, 95) - np.percentile(z, 5)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--lidar', required=True); ap.add_argument('--tables', required=True); ap.add_argument('--labels', required=True)
    ap.add_argument('--out', required=True); ap.add_argument('--la-min', type=float, default=1.5); ap.add_argument('--la-max', type=float, default=8.0)
    ap.add_argument('--patch-m', type=float, default=1.5); ap.add_argument('--min-points', type=int, default=30)
    add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs([a.out], overwrite=a.overwrite)
    od = read_table(Path(a.tables) / 'platform__odom.csv.gz'); im = read_table(Path(a.tables) / 'sensors__imu_0__data.csv.gz')
    q = (im['qx'], im['qy'], im['qz'], im['qw']) if 'qx' in im else tuple(im['orientation.' + c] for c in 'xyzw')
    roll = np.arctan2(2 * (q[3] * q[0] + q[1] * q[2]), 1 - 2 * (q[0] ** 2 + q[1] ** 2)); pitch = np.arcsin(np.clip(2 * (q[3] * q[1] - q[2] * q[0]), -1, 1))
    ot = od['t']; yaw = np.unwrap(od['yaw'])
    idx = list(csv.DictReader(open(Path(a.lidar) / 'lidar_index.csv'))); st = np.array([float(r['t']) for r in idx])
    sx, sy = np.interp(st, ot, od['x']), np.interp(st, ot, od['y'])
    L = list(csv.DictReader(open(a.labels)))
    P = np.array([[float(r['x']), float(r['y']), float(r['yaw']), float(r['t_start'])] for r in L])
    acc = {i: [] for i in range(len(L))}; h = a.patch_m / 2
    for k, r in enumerate(idx):
        d = np.hypot(P[:, 0] - sx[k], P[:, 1] - sy[k]); near = np.flatnonzero((d >= a.la_min) & (d <= a.la_max) & (st[k] < P[:, 3]))
        if not len(near):
            continue
        xyz = np.load(Path(a.lidar) / 'lidar_npz' / f"{r['file']}.npz")['xyz'].astype(np.float64)
        R = rot(np.interp(st[k], im['t'], roll), np.interp(st[k], im['t'], pitch), np.interp(st[k], ot, yaw))
        W = xyz @ R.T + np.array([sx[k], sy[k], 0.0])
        rr = np.hypot(xyz[:, 0], xyz[:, 1]); W = W[(rr > a.la_min - 0.5) & (rr < a.la_max + 1.5)]
        for i in near:
            cs, sn = np.cos(P[i, 2]), np.sin(P[i, 2]); dx, dy = W[:, 0] - P[i, 0], W[:, 1] - P[i, 1]
            f = dx * cs + dy * sn; l = -dx * sn + dy * cs; m = (np.abs(f) <= h) & (np.abs(l) <= h)
            if m.any():
                acc[i].append(np.c_[f[m], l[m], W[m, 2]])
    rows = []
    for i, r in enumerate(L):
        row = dict(patch_id=f"{r['session']}_{r['run']}_{int(r['unit']):05d}", n_scans=len(acc[i]))
        pts = np.vstack(acc[i]) if acc[i] else np.zeros((0, 3)); row['n_points'] = len(pts)
        if len(pts) >= a.min_points:
            row.update(plane_feats(pts[:, 0], pts[:, 1], pts[:, 2]))
        rows.append(row)
    keys = ['patch_id', 'n_scans', 'n_points', 'slope_along_deg', 'slope_cross_deg', 'rough_m', 'step_m', 'obst_m', 'z_range_m']
    with open(a.out, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(rows)
    ok = sum('rough_m' in r for r in rows); print(f'{len(rows)} patches, {ok} with >= {a.min_points} points -> {a.out}')


if __name__ == '__main__':
    main()

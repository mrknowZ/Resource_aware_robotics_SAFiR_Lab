#!/usr/bin/env python3
"""Estimate the D435 height and tilt from its own ground motion + odometry (plane-induced homography). REAL, offline.

For two frames on straight, level-speed driving, the ground plane maps frame 1 -> frame 2 by
    H = K (R - t nᵀ / h) K⁻¹
with R, t the camera motion (from odometry + IMU, expressed through the candidate mount) and n, h the ground normal and
camera height in frame 1. ORB features below the horizon are matched between the frames (RANSAC homography inliers =
ground points). For a candidate mount (height h, pitch, roll; positive pitch = tilted down) the predicted H maps the
frame-1 inliers into frame 2; the score is the median reprojection error (px) over all pairs. A grid search then
coordinate descent minimises it on FIT pairs; CHECK pairs (alternate) give the reported error, with the error of a
nominal level mount at 0.30 m for comparison. Odometry translation is used as metric scale, so wheel-odometry scale
error (a few %) maps directly into the height estimate.

Usage: calibrate_front_camera_motion.py --frames-dir DIR --frames-index CSV.GZ --odom TABLE --imu TABLE --info TABLE
       --out JSON [--t-range T0 T1] [--pairs 200] [--gap-s 0.4]
"""
import argparse
import csv
import gzip
import json
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_outdoor_patch_labels import read_table  # noqa: E402
from calibrate_front_camera import OPT2LINK, rot  # noqa: E402


def predicted_H(params, K, pose1, pose2, xc=0.2):
    """Ground-plane homography frame1 -> frame2 for a mount (h, pitch_m, roll_m); poses (x, y, yaw, roll, pitch)."""
    h, pm, rm = params
    def cam(pose):
        x, y, yaw, rr, pr = pose; Rr = rot(rr, pr, yaw)
        return Rr @ rot(rm, pm, 0.0) @ OPT2LINK, np.array([x, y, 0.0]) + Rr @ np.array([xc, 0.0, h])
    R1, c1 = cam(pose1); R2, c2 = cam(pose2)
    # world point X on ground z=0; camera coords Xi = Ri^T (X - ci). Plane in cam1: n1^T X1 = d1 with n1 = R1^T e_z,
    # d1 = -c1_z (distance sign). X2 = R X1 + t with R = R2^T R1, t = R2^T (c1 - c2).
    R = R2.T @ R1; t = R2.T @ (c1 - c2)
    n1 = R1.T @ np.array([0, 0, 1.0]); d1 = -c1[2]            # n1·X1 = d1 for ground points
    Hm = R + np.outer(t, n1) / d1
    return K @ Hm @ np.linalg.inv(K)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for k in ('frames_dir', 'frames_index', 'odom', 'imu', 'info', 'out'):
        ap.add_argument('--' + k.replace('_', '-'), dest=k, required=True)
    ap.add_argument('--t-range', type=float, nargs=2, default=None); ap.add_argument('--pairs', type=int, default=200)
    ap.add_argument('--gap-s', type=float, default=0.4)
    a = ap.parse_args()
    info = read_table(a.info); K = np.array([[info['k.0'][0], 0, info['k.2'][0]], [0, info['k.4'][0], info['k.5'][0]], [0, 0, 1]])
    od = read_table(a.odom); im = read_table(a.imu)
    q = (im['qx'], im['qy'], im['qz'], im['qw']) if 'qx' in im else tuple(im['orientation.' + c] for c in 'xyzw')
    roll = np.arctan2(2 * (q[3] * q[0] + q[1] * q[2]), 1 - 2 * (q[0] ** 2 + q[1] ** 2))
    pitch = np.arcsin(np.clip(2 * (q[3] * q[1] - q[2] * q[0]), -1, 1))
    ot = od['t']; yaw_u = np.unwrap(od['yaw'])
    pose = lambda t: (np.interp(t, ot, od['x']), np.interp(t, ot, od['y']), np.interp(t, ot, yaw_u),
                      np.interp(t, im['t'], roll), np.interp(t, im['t'], pitch))
    rows = list(csv.DictReader(gzip.open(a.frames_index, 'rt')))
    have = {int(p.stem) for p in Path(a.frames_dir).glob('*.jpg')}
    rows = [r for r in rows if int(r['frame']) in have and (a.t_range is None or a.t_range[0] <= float(r['t']) <= a.t_range[1])]
    tt = np.array([float(r['t']) for r in rows])
    v = np.abs(np.interp(tt, ot, od['vx'])); wz = np.abs(np.interp(tt, ot, od['wz']))
    cand = np.flatnonzero((v > 0.4) & (wz < 0.05))
    orb = cv2.ORB_create(1500); bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
    mask = np.zeros((int(info['height'][0]), int(info['width'][0])), np.uint8); mask[300:, :] = 255   # ground rows
    pairs = []
    for i in cand[np.linspace(0, len(cand) - 1, min(len(cand), a.pairs * 3)).astype(int)]:
        j = np.searchsorted(tt, tt[i] + a.gap_s)
        if j >= len(tt) or abs(tt[j] - tt[i] - a.gap_s) > 0.1 or wz[min(j, len(wz) - 1)] > 0.05:
            continue
        g1 = cv2.imread(str(Path(a.frames_dir) / f"{int(rows[i]['frame']):06d}.jpg"), cv2.IMREAD_GRAYSCALE)
        g2 = cv2.imread(str(Path(a.frames_dir) / f"{int(rows[j]['frame']):06d}.jpg"), cv2.IMREAD_GRAYSCALE)
        k1, d1 = orb.detectAndCompute(g1, mask); k2, d2 = orb.detectAndCompute(g2, None)
        if d1 is None or d2 is None:
            continue
        mt = bf.match(d1, d2)
        if len(mt) < 30:
            continue
        p1 = np.float32([k1[m.queryIdx].pt for m in mt]); p2 = np.float32([k2[m.trainIdx].pt for m in mt])
        Hf, inl = cv2.findHomography(p1, p2, cv2.RANSAC, 2.0)
        if Hf is None or inl.sum() < 25:
            continue
        inl = inl.ravel().astype(bool)
        pairs.append((p1[inl], p2[inl], pose(tt[i]), pose(tt[j])))
        if len(pairs) >= a.pairs:
            break
    print(f'{len(pairs)} frame pairs with ground matches', flush=True)

    def err(params, P):
        e = []
        for p1, p2, q1, q2 in P:
            Hm = predicted_H(params, K, q1, q2)
            pr = cv2.perspectiveTransform(p1[None], Hm)[0]
            e.append(np.median(np.hypot(*(pr - p2).T)))
        return float(np.median(e))
    fit, chk = pairs[0::2], pairs[1::2]
    best = None
    for h in np.arange(0.15, 0.71, 0.05):
        for pm in np.radians(np.arange(-8, 9, 2)):
            e = err((h, pm, 0.0), fit)
            if best is None or e < best[0]:
                best = (e, np.array([h, pm, 0.0]))
    p = best[1].copy(); ebest = best[0]; steps = np.array([0.02, np.radians(0.5), np.radians(0.5)])
    for _ in range(8):
        improved = False
        for k in range(3):
            for sgn in (1, -1):
                trial = p.copy(); trial[k] += sgn * steps[k]; e = err(trial, fit)
                if e < ebest:
                    ebest, p, improved = e, trial, True
        if not improved:
            steps /= 2
    # sensitivity: error at height ±20 %
    sens = {f'h x{f}': round(err((p[0] * f, p[1], p[2]), chk), 3) for f in (0.8, 0.9, 1.1, 1.2)}
    res = dict(height_m=round(float(p[0]), 3), mount_pitch_deg=round(float(np.degrees(p[1])), 2),
               mount_roll_deg=round(float(np.degrees(p[2])), 2), median_reproj_px_fit=round(ebest, 3),
               median_reproj_px_check=round(err(p, chk), 3), median_reproj_px_check_nominal=round(err((0.30, 0.0, 0.0), chk), 3),
               n_fit=len(fit), n_check=len(chk), check_error_if_height_scaled=sens, gap_s=a.gap_s,
               note='plane-induced homography from odometry motion; positive pitch = down; forward offset fixed at 0.20 m')
    json.dump(res, open(a.out, 'w'), indent=1); print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()

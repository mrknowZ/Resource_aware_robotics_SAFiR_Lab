#!/usr/bin/env python3
"""Estimate the D435 mounting pose on the Jackal from the drone map (the mount was never recorded). REAL data, offline.

For a front-camera frame at robot time t: robot pose (x, y, yaw) from odometry, roll/pitch from imu_0/data
orientation. A candidate mount (height h above the ground, forward offset xc, mount pitch/roll/yaw) maps every
ground-region pixel to a ground point (flat-ground assumption, as in the paper §III-B), which is looked up in the
odometry-frame drone mosaic (build_odom_mosaic.py). Score = normalised cross-correlation between the gradient
magnitude of the real frame and of the re-rendered mosaic, over pixels whose ground point is 1–6 m ahead and inside
the mosaic. Parameters are found by a coarse grid then coordinate descent on FIT frames; the score on separate
CHECK frames (every other selected frame) is reported, with the score of the nominal level mount for comparison.
Pixel->ray: optical (x right, y down, z forward) -> camera link (x fwd, y left, z up); positive pitch = tilted down.

Usage: calibrate_front_camera.py --frames-dir DIR --frames-index CSV.GZ --odom TABLE --imu TABLE --info TABLE
       --mosaic NPZ --out JSON [--t-range T0 T1] [--n 40]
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


def rot(roll, pitch, yaw):
    cr, sr, cp, sp, cy, sy = np.cos(roll), np.sin(roll), np.cos(pitch), np.sin(pitch), np.cos(yaw), np.sin(yaw)
    Rx = np.array([[1, 0, 0], [0, cr, -sr], [0, sr, cr]]); Ry = np.array([[cp, 0, sp], [0, 1, 0], [-sp, 0, cp]])
    Rz = np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]])
    return Rz @ Ry @ Rx


OPT2LINK = np.array([[0, 0, 1], [-1, 0, 0], [0, -1, 0]], float)   # optical -> camera link


def ground_points(params, pose, K, uv, scale):
    """params (h, xc, pitch_m, roll_m, yaw_m); pose (x, y, yaw, roll, pitch); uv pixels at full camera resolution."""
    h, xc, pm, rm, ym = params; x, y, yaw, rr, pr = pose
    Rrob = rot(rr, pr, yaw); Rcam = Rrob @ rot(rm, pm, ym) @ OPT2LINK
    d = np.c_[(uv[:, 0] - K[0, 2]) / K[0, 0], (uv[:, 1] - K[1, 2]) / K[1, 1], np.ones(len(uv))] @ Rcam.T
    c = np.array([x, y, 0.0]) + Rrob @ np.array([xc, 0.0, h])
    ok = d[:, 2] < -1e-3
    tt = np.where(ok, -c[2] / np.where(ok, d[:, 2], -1), np.nan)
    P = c[:2] + tt[:, None] * d[:, :2]
    rng = tt * np.hypot(d[:, 0], d[:, 1])
    return P, rng


def render(params, pose, K, uv, mos, gray_shape):
    P, rng = ground_points(params, pose, K, uv, None)
    rgb, valid, x0, y0, res = mos
    j = np.floor((P[:, 0] - x0) / res).astype(int); i = np.floor((P[:, 1] - y0) / res).astype(int)
    ok = np.isfinite(rng) & (rng > 1.0) & (rng < 6.0) & (i >= 0) & (i < valid.shape[0]) & (j >= 0) & (j < valid.shape[1])
    ok[ok] = valid[i[ok], j[ok]]
    out = np.full(len(uv), np.nan); out[ok] = rgb[i[ok], j[ok]].astype(float).mean(1)
    return out.reshape(gray_shape), ok.reshape(gray_shape)


def grad(img):
    g = np.nan_to_num(img, nan=float(np.nanmean(img)) if np.isfinite(img).any() else 0.0).astype(np.float32)
    g = cv2.GaussianBlur(g, (3, 3), 0.8)
    return np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1))


def score(params, frames, K, uv, mos, shape):
    vals = []
    for img_g, pose in frames:
        syn, ok = render(params, pose, K, uv, mos, shape)
        ok2 = ok & np.roll(ok, 1, 0) & np.roll(ok, -1, 0) & np.roll(ok, 1, 1) & np.roll(ok, -1, 1)
        if ok2.sum() < 300:
            continue
        a = grad(img_g)[ok2]; b = grad(syn)[ok2]
        a = (a - a.mean()) / (a.std() + 1e-6); b = (b - b.mean()) / (b.std() + 1e-6)
        vals.append(float((a * b).mean()))
    return float(np.mean(vals)) if vals else -1.0, len(vals)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for k in ('frames_dir', 'frames_index', 'odom', 'imu', 'info', 'mosaic', 'out'):
        ap.add_argument('--' + k.replace('_', '-'), dest=k, required=True)
    ap.add_argument('--t-range', type=float, nargs=2, default=None); ap.add_argument('--n', type=int, default=40)
    ap.add_argument('--work', type=int, default=160, help='working image width (px)')
    a = ap.parse_args()
    info = read_table(a.info); K = np.array([[info['k.0'][0], 0, info['k.2'][0]], [0, info['k.4'][0], info['k.5'][0]], [0, 0, 1]])
    W, H = int(info['width'][0]), int(info['height'][0]); sc = a.work / W; ws, hs = a.work, int(round(H * sc))
    vv, uu = np.mgrid[0:hs, 0:ws]; uv = np.c_[(uu.ravel() + 0.5) / sc, (vv.ravel() + 0.5) / sc]
    od = read_table(a.odom); im = read_table(a.imu)
    q = (im['qx'], im['qy'], im['qz'], im['qw']) if 'qx' in im else tuple(im['orientation.' + c] for c in 'xyzw')
    roll = np.arctan2(2 * (q[3] * q[0] + q[1] * q[2]), 1 - 2 * (q[0] ** 2 + q[1] ** 2))
    pitch = np.arcsin(np.clip(2 * (q[3] * q[1] - q[2] * q[0]), -1, 1))
    m = np.load(a.mosaic); mos = (m['rgb'], m['valid'], float(m['x0']), float(m['y0']), float(m['res']))
    rows = list(csv.DictReader(gzip.open(a.frames_index, 'rt')))
    have = {int(p.stem) for p in Path(a.frames_dir).glob('*.jpg')}
    rows = [r for r in rows if int(r['frame']) in have and (a.t_range is None or a.t_range[0] <= float(r['t']) <= a.t_range[1])]
    ot = od['t']; v = np.abs(np.interp([float(r['t']) for r in rows], ot, od['vx']))
    rows = [r for r, s in zip(rows, v) if s > 0.3]                 # moving frames only
    sel = [rows[i] for i in np.linspace(0, len(rows) - 1, a.n).astype(int)]
    frames = []
    yaw_u = np.unwrap(od['yaw'])
    for r in sel:
        t = float(r['t']); img = cv2.imread(str(Path(a.frames_dir) / f"{int(r['frame']):06d}.jpg"), cv2.IMREAD_GRAYSCALE)
        img = cv2.resize(img, (ws, hs), interpolation=cv2.INTER_AREA).astype(float)
        pose = (np.interp(t, ot, od['x']), np.interp(t, ot, od['y']), np.interp(t, ot, yaw_u),
                np.interp(t, im['t'], roll), np.interp(t, im['t'], pitch))
        frames.append((img, pose))
    fit, chk = frames[0::2], frames[1::2]
    nominal = np.array([0.30, 0.20, 0.0, 0.0, 0.0])
    best = (score(nominal, fit, K, uv, mos, (hs, ws))[0], nominal.copy())
    for h in (0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50, 0.55, 0.60):                # coarse grid on the two dominant parameters
        for pm in np.radians([-6, -4, -2, 0, 2, 4, 6, 8]):
            p = np.array([h, 0.20, pm, 0.0, 0.0]); s = score(p, fit, K, uv, mos, (hs, ws))[0]
            if s > best[0]:
                best = (s, p)
    steps = np.array([0.02, 0.05, np.radians(1.0), np.radians(1.0), np.radians(1.0)]); p = best[1].copy(); sbest = best[0]
    for it in range(6):                                            # coordinate descent, halving steps
        improved = False
        for k in range(5):
            for sgn in (1, -1):
                trial = p.copy(); trial[k] += sgn * steps[k]; s = score(trial, fit, K, uv, mos, (hs, ws))[0]
                if s > sbest:
                    sbest, p, improved = s, trial, True
        if not improved:
            steps /= 2
    s_fit, n_fit = score(p, fit, K, uv, mos, (hs, ws)); s_chk, n_chk = score(p, chk, K, uv, mos, (hs, ws))
    s_nom, _ = score(nominal, chk, K, uv, mos, (hs, ws))
    res = dict(height_m=round(float(p[0]), 3), forward_offset_m=round(float(p[1]), 3), mount_pitch_deg=round(float(np.degrees(p[2])), 2),
               mount_roll_deg=round(float(np.degrees(p[3])), 2), mount_yaw_deg=round(float(np.degrees(p[4])), 2),
               ncc_fit=round(s_fit, 3), n_fit=n_fit, ncc_check=round(s_chk, 3), n_check=n_chk, ncc_check_nominal_level_mount=round(s_nom, 3),
               intrinsics=dict(fx=float(K[0, 0]), fy=float(K[1, 1]), cx=float(K[0, 2]), cy=float(K[1, 2]), width=W, height=H),
               note='positive pitch = camera tilted down; ground assumed flat; robot roll/pitch from imu_0/data per frame')
    json.dump(res, open(a.out, 'w'), indent=1); print(json.dumps(res, indent=1))
    # overlay for visual inspection: real frame edges vs rendered mosaic on CHECK frames
    tiles = []
    vv2, uu2 = np.mgrid[0:H // 2, 0:W // 2]; uv2 = np.c_[(uu2.ravel() + 0.5) * 2, (vv2.ravel() + 0.5) * 2]
    for img_g, pose in chk[:6]:
        syn, ok = render(p, pose, K, uv2, mos, (H // 2, W // 2))
        real = cv2.resize(img_g, (W // 2, H // 2)).astype(np.uint8)
        over = cv2.cvtColor(real, cv2.COLOR_GRAY2BGR); s8 = np.nan_to_num(syn).astype(np.uint8)
        over[ok] = (0.5 * over[ok] + 0.5 * np.stack([s8[ok] * 0, s8[ok], s8[ok]], 1)).astype(np.uint8)
        tiles.append(np.hstack([cv2.cvtColor(real, cv2.COLOR_GRAY2BGR), over]))
    if tiles:
        cv2.imwrite(str(Path(a.out).with_suffix('.jpg')), np.vstack(tiles))


if __name__ == '__main__':
    main()

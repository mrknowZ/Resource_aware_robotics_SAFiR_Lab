#!/usr/bin/env python3
"""Refine the s1 → s3 R1 LiDAR registration per window with ROAD PAINT seen by the s1 front camera and the s3 drone
mosaic. REAL data; read-only on inputs.

Why: the ground-level check (check_registration_bev.py) showed lateral errors from 0.1 m to ~3 m after the LiDAR
registration, and single patches cannot fix the along-track position (straight lines).
How, per ACCEPTED window (results/20261011_session_registration/registration.json):
  - up to 24 patches; for each, the s1 front frame that saw it from 2.5–4.5 m is rendered as a 4 × 4 m ground image
    (D435 mount derived from depth) in WINDOW axes (the window's median heading), and the s3 R1 mosaic is rendered in
    the same axes around the registered position, ±3 m larger;
  - paint images (white top-hat), normalised cross-correlation maps; maps of patches with paint are SUMMED (one rigid
    transform per window, so they share one peak) → translation correction;
  - split-half check: the correction from odd patches vs from even patches.
  ACCEPT the correction if ≥ 4 patches with paint, the summed peak is unique (≥ 1.15 × the best value ≥ 0.5 m away) and
  the halves agree within 0.3 m. Otherwise keep the LiDAR transform and mark the window "lidar_only".
Writes results/20261011_session_registration/{paint_refinement.json, registered_patches_s1_refined.csv}.
"""

if __package__:
    from .output_safety import guard_outputs, consume_overwrite_flag
else:
    from output_safety import guard_outputs, consume_overwrite_flag
import csv
import gzip
import json
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_outdoor_patch_labels import read_table  # noqa: E402
from front_camera_model import camera_pose, load_calib, project  # noqa: E402
from register_sessions_lidar import windows  # noqa: E402
from check_registration_bev import paint  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT / 'results/20261011_session_registration'
S1 = ROOT / 'datasets/field/20260926_jackal_outdoor_s1/clean_v1'
RES = 0.025; HALF = 2.0; SEARCH = 3.0


def main():
    guard_outputs([OUT / 'paint_refinement.json', OUT / 'registered_patches_s1_refined.csv'], overwrite=consume_overwrite_flag())
    cal, _, _ = load_calib(ROOT / 'config/field/camera/j100_0751_d435_mount_DEPTH_20261011.json')
    reg = json.load(open(OUT / 'registration.json'))['s1']; WIN = windows('s1')
    mos = np.load(ROOT / 'results/20261010_s3_deployment/mosaic_r1.npz'); M = cv2.cvtColor(mos['rgb'], cv2.COLOR_RGB2GRAY)
    V = mos['valid']; mx, my, mres = float(mos['x0']), float(mos['y0']), float(mos['res'])
    info = read_table(S1 / 'tables/sensors__camera_0__color__camera_info.csv.gz')
    K = np.array([[info['k.0'][0], 0, info['k.2'][0]], [0, info['k.4'][0], info['k.5'][0]], [0, 0, 1]])
    od = read_table(S1 / 'tables/platform__odom.csv.gz'); im = read_table(S1 / 'tables/sensors__imu_0__data.csv.gz')
    q = (im['qx'], im['qy'], im['qz'], im['qw'])
    roll = np.arctan2(2 * (q[3] * q[0] + q[1] * q[2]), 1 - 2 * (q[0] ** 2 + q[1] ** 2)); pitch = np.arcsin(np.clip(2 * (q[3] * q[1] - q[2] * q[0]), -1, 1))
    ft = {int(r['frame']): float(r['t']) for r in csv.DictReader(gzip.open(S1 / 'media/d435_color_frames.csv.gz', 'rt'))}
    have = np.array(sorted(int(p.stem) for p in (S1 / 'media/color_jpg').glob('*.jpg'))); ht = np.array([ft[h] for h in have])
    yaw_od = np.unwrap(od['yaw']); n = int(2 * HALF / RES); m2 = int(2 * (HALF + SEARCH) / RES)
    u = (np.arange(n) + 0.5) * RES - HALF; FW, LF = np.meshgrid(u[::-1], u[::-1], indexing='ij')
    u2 = (np.arange(m2) + 0.5) * RES - (HALF + SEARCH); F2, L2 = np.meshgrid(u2[::-1], u2[::-1], indexing='ij')
    rng = np.random.default_rng(0); out = []; rows_csv = []
    for wi, (w, r) in enumerate(zip(WIN, reg)):
        rec = dict(window=wi, run=w['run'], t0=w['t0'], lidar_status=r.get('status'))
        if r.get('status') != 'ACCEPT':
            out.append(rec); continue
        Rf, tf = np.array(r['R']), np.array(r['t'])
        wy = float(np.median([float(x['yaw']) for x in w['rows']])); c, s = np.cos(wy), np.sin(wy)
        maps = []
        for row in rng.permutation(w['rows'])[:24]:
            px, py, tc = float(row['x']), float(row['y']), (float(row['t_start']) + float(row['t_end'])) / 2
            tt = np.linspace(tc - 12, tc, 241); d = np.hypot(np.interp(tt, od['t'], od['x']) - px, np.interp(tt, od['t'], od['y']) - py)
            ok = (d > 2.5) & (d < 4.5)
            if not ok.any():
                continue
            k = int(np.argmin(np.abs(ht - tt[ok][np.argmin(np.abs(d[ok] - 3.5))])))
            t = ht[k]; img = cv2.imread(str(S1 / 'media/color_jpg' / f'{have[k]:06d}.jpg'), cv2.IMREAD_GRAYSCALE)
            Rc, C = camera_pose(cal, np.interp(t, od['t'], od['x']), np.interp(t, od['t'], od['y']), np.interp(t, od['t'], yaw_od),
                                np.interp(t, im['t'], roll), np.interp(t, im['t'], pitch))
            uv, z = project(K, Rc, C, np.c_[(px + c * FW - s * LF).ravel(), (py + s * FW + c * LF).ravel(), np.zeros(FW.size)])
            ux = uv[:, 0].reshape(n, n).astype(np.float32); uy = uv[:, 1].reshape(n, n).astype(np.float32)
            inside = (z.reshape(n, n) > 0.5) & (ux >= 0) & (ux < img.shape[1] - 1) & (uy >= 0) & (uy < img.shape[0] - 1)
            if inside.mean() < 0.6:
                continue
            A = paint(cv2.remap(img, ux, uy, cv2.INTER_LINEAR), inside)
            G2 = np.c_[(px + c * F2 - s * L2).ravel(), (py + s * F2 + c * L2).ravel()] @ Rf.T + tf
            cc = ((G2[:, 0] - mx) / mres).reshape(m2, m2).astype(np.float32); rr = ((G2[:, 1] - my) / mres).reshape(m2, m2).astype(np.float32)
            vw = cv2.remap(V.astype(np.uint8), cc, rr, cv2.INTER_NEAREST)
            if vw.mean() < 0.3:
                continue
            B = paint(cv2.remap(M, cc, rr, cv2.INTER_LINEAR), vw > 0)
            if A.sum() < 200 or B.sum() < 200:
                continue
            maps.append(cv2.matchTemplate(B, A, cv2.TM_CCOEFF_NORMED))

        def peak(ms):
            Sm = np.sum(ms, 0); _, v1, _, loc = cv2.minMaxLoc(Sm); S2 = Sm.copy(); cv2.circle(S2, loc, int(0.5 / RES), -1e9, -1)
            off = (np.array(loc) - np.array(Sm.shape[::-1]) // 2) * RES
            return np.array([-off[1], -off[0]]), float(v1 / max(S2.max(), 1e-6))   # (forward, left) in window axes
        rec['n_paint'] = len(maps)
        if len(maps) >= 4:
            d, uniq = peak(maps); da, _ = peak(maps[0::2]); db, _ = peak(maps[1::2]); split = float(np.hypot(*(da - db)))
            ok = uniq >= 1.15 and split <= 0.3
            dw = np.array([c * d[0] - s * d[1], s * d[0] + c * d[1]])            # window axes -> s1 odometry axes
            corr = Rf @ dw                                                       # -> s3 frame
            rec.update(correction_fwd_left_m=d.round(3).tolist(), correction_m=round(float(np.hypot(*d)), 3), uniqueness=round(uniq, 2),
                       split_half_m=round(split, 3), status='paint_refined' if ok else 'lidar_only')
            if ok:
                tf = tf + corr
        else:
            rec['status'] = 'lidar_only'
        out.append(rec); print(json.dumps({k: rec.get(k) for k in ('run', 'n_paint', 'correction_fwd_left_m', 'uniqueness', 'split_half_m', 'status')}))
        for x in w['rows']:
            pp = Rf @ np.array([float(x['x']), float(x['y'])]) + tf; yaw = float(x['yaw']) + np.arctan2(Rf[1, 0], Rf[0, 0])
            rows_csv.append(dict(patch_id=f"s1_{x['run']}_{int(x['unit']):05d}", target='s3r1', x=round(pp[0], 3), y=round(pp[1], 3),
                                 yaw=round(float(np.arctan2(np.sin(yaw), np.cos(yaw))), 4), registration=rec['status']))
    json.dump(out, open(OUT / 'paint_refinement.json', 'w'), indent=1)
    with open(OUT / 'registered_patches_s1_refined.csv', 'w', newline='') as f:
        wr = csv.DictWriter(f, fieldnames=list(rows_csv[0])); wr.writeheader(); wr.writerows(rows_csv)
    print({k: sum(1 for o in out if o.get('status') == k) for k in ('paint_refined', 'lidar_only')})


if __name__ == '__main__':
    main()

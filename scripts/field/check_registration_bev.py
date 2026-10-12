#!/usr/bin/env python3
"""Ground-level check of the LiDAR session registration: s1 front-camera bird's-eye view vs the s3 drone mosaic.
REAL data; read-only.

For sampled s1 patches in ACCEPTED windows: take the s1 front frame that saw the patch from 2.5–4.5 m, render a
4 m × 4 m ground image around the patch centre (2.5 cm/px, patch axes) with the D435 mount derived from depth
(config/field/camera/j100_0751_d435_mount_DEPTH_20261011.json), map it into the s3 R1 frame with the window's
registration, and find it in the s3 R1 drone mosaic (results/20261010_s3_deployment/mosaic_r1.npz, 2.5 cm/px) by
normalised cross-correlation of local-contrast images over ±1.5 m.
Matching uses ROAD PAINT only (white top-hat), search ±4 m; asphalt grain gave no usable peak.
Reports per patch: the offset of the best match (m), its NCC, and a peak-uniqueness ratio. A clear match (NCC ≥ 0.3,
uniqueness ≥ 1.2) with a small offset confirms the registration at ground level. Featureless asphalt gives no clear
peak; those patches are counted, not used.
Writes results/20261011_session_registration/bev_check.{json,md} and bev_check_examples.jpg.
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

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_outdoor_patch_labels import read_table  # noqa: E402
from front_camera_model import camera_pose, load_calib, project  # noqa: E402
from register_sessions_lidar import windows  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT / 'results/20261011_session_registration'
S1 = ROOT / 'datasets/field/20260926_jackal_outdoor_s1/clean_v1'
RES = 0.025; HALF = 2.0; SEARCH = 4.0


def paint(g, valid=None):
    """Bright road paint: white top-hat (> 25 grey levels above a 0.5 m local median), blurred 5 cm."""
    g = g.astype(np.uint8); bg = cv2.medianBlur(g, 21); m = (g.astype(np.int16) - bg > 25).astype(np.float32)
    if valid is not None:
        m[~valid] = 0
    return cv2.GaussianBlur(m, (0, 0), 2)


def norm(g):
    g = g.astype(np.float32); m = cv2.GaussianBlur(g, (0, 0), 8); s = np.sqrt(cv2.GaussianBlur((g - m) ** 2, (0, 0), 8)) + 2
    return (g - m) / s


def main():
    overwrite = consume_overwrite_flag()
    guard_outputs([OUT / 'bev_check.json', OUT / 'bev_check_examples.jpg'], overwrite=overwrite)
    cal, status, _ = load_calib(ROOT / 'config/field/camera/j100_0751_d435_mount_DEPTH_20261011.json')
    reg = json.load(open(OUT / 'registration.json'))['s1']; WIN = windows('s1')
    mos = np.load(ROOT / 'results/20261010_s3_deployment/mosaic_r1.npz'); M = cv2.cvtColor(mos['rgb'], cv2.COLOR_RGB2GRAY) if mos['rgb'].shape[2] == 3 else mos['rgb']
    V = mos['valid']; mx, my, mres = float(mos['x0']), float(mos['y0']), float(mos['res'])
    info = read_table(S1 / 'tables/sensors__camera_0__color__camera_info.csv.gz')
    K = np.array([[info['k.0'][0], 0, info['k.2'][0]], [0, info['k.4'][0], info['k.5'][0]], [0, 0, 1]])
    od = read_table(S1 / 'tables/platform__odom.csv.gz'); im = read_table(S1 / 'tables/sensors__imu_0__data.csv.gz')
    q = (im['qx'], im['qy'], im['qz'], im['qw'])
    roll = np.arctan2(2 * (q[3] * q[0] + q[1] * q[2]), 1 - 2 * (q[0] ** 2 + q[1] ** 2)); pitch = np.arcsin(np.clip(2 * (q[3] * q[1] - q[2] * q[0]), -1, 1))
    fr = list(csv.DictReader(__import__('gzip').open(S1 / 'media/d435_color_frames.csv.gz', 'rt'))); ft = {int(r['frame']): float(r['t']) for r in fr}
    have = np.array(sorted(int(p.stem) for p in (S1 / 'media/color_jpg').glob('*.jpg'))); ht = np.array([ft[h] for h in have])
    yaw_od = np.unwrap(od['yaw']); n = int(2 * HALF / RES)
    u = (np.arange(n) + 0.5) * RES - HALF; FW, LF = np.meshgrid(u[::-1], u[::-1], indexing='ij')   # rows: forward (top = far), cols: left (left = +)
    rng = np.random.default_rng(0); rows_out = []; examples = []
    for w, r in zip(WIN, reg):
        if r.get('status') != 'ACCEPT':
            continue
        Rf, tf = np.array(r['R']), np.array(r['t']); dyaw = np.arctan2(Rf[1, 0], Rf[0, 0])
        for row in rng.choice(w['rows'], min(6, len(w['rows'])), replace=False):
            px, py, pyaw, tc = float(row['x']), float(row['y']), float(row['yaw']), (float(row['t_start']) + float(row['t_end'])) / 2
            # frame when the robot was 2.5–4.5 m before the patch centre
            tt = np.linspace(tc - 12, tc, 241); xs, ys = np.interp(tt, od['t'], od['x']), np.interp(tt, od['t'], od['y'])
            d = np.hypot(xs - px, ys - py); ok = (d > 2.5) & (d < 4.5)
            if not ok.any():
                continue
            tf_ = tt[ok][np.argmin(np.abs(d[ok] - 3.5))]; k = int(np.argmin(np.abs(ht - tf_)))
            if abs(ht[k] - tf_) > 0.1:
                continue
            t = ht[k]; img = cv2.imread(str(S1 / 'media/color_jpg' / f'{have[k]:06d}.jpg'), cv2.IMREAD_GRAYSCALE)
            Rc, C = camera_pose(cal, np.interp(t, od['t'], od['x']), np.interp(t, od['t'], od['y']), np.interp(t, od['t'], yaw_od),
                                np.interp(t, im['t'], roll), np.interp(t, im['t'], pitch))
            c, s = np.cos(pyaw), np.sin(pyaw)
            GX = px + c * FW - s * LF; GY = py + s * FW + c * LF
            uv, z = project(K, Rc, C, np.c_[GX.ravel(), GY.ravel(), np.zeros(GX.size)])
            mx_ = uv[:, 0].reshape(n, n).astype(np.float32); my_ = uv[:, 1].reshape(n, n).astype(np.float32)
            inside = (z.reshape(n, n) > 0.5) & (mx_ >= 0) & (mx_ < img.shape[1] - 1) & (my_ >= 0) & (my_ < img.shape[0] - 1)
            if inside.mean() < 0.6:
                continue
            bev = cv2.remap(img, mx_, my_, cv2.INTER_LINEAR)
            # mosaic window (larger by SEARCH) in the same patch axes, in the s3 frame
            m2 = int(2 * (HALF + SEARCH) / RES); u2 = (np.arange(m2) + 0.5) * RES - (HALF + SEARCH)
            F2, L2 = np.meshgrid(u2[::-1], u2[::-1], indexing='ij')
            G2 = np.c_[(px + c * F2 - s * L2).ravel(), (py + s * F2 + c * L2).ravel()] @ Rf.T + tf
            cc = ((G2[:, 0] - mx) / mres).reshape(m2, m2).astype(np.float32); rr = ((G2[:, 1] - my) / mres).reshape(m2, m2).astype(np.float32)
            mw = cv2.remap(M, cc, rr, cv2.INTER_LINEAR); vw = cv2.remap(V.astype(np.uint8), cc, rr, cv2.INTER_NEAREST)
            if vw.mean() < 0.3:
                rows_out.append(dict(patch_id=f"s1_{row['run']}_{int(row['unit']):05d}", status='no_mosaic')); continue
            A = paint(bev, inside); B = paint(mw, vw > 0)
            if A.sum() < 200 or B.sum() < 200:                 # no paint in view: cannot check here
                rows_out.append(dict(patch_id=f"s1_{row['run']}_{int(row['unit']):05d}", status='no_paint')); continue
            R_ = cv2.matchTemplate(B, A, cv2.TM_CCOEFF_NORMED); _, v1, _, loc = cv2.minMaxLoc(R_)
            R2 = R_.copy(); cv2.circle(R2, loc, int(0.3 / RES), -1, -1); v2 = R2.max()
            off = (np.array(loc) - np.array(R_.shape[::-1]) // 2) * RES     # (cols = left axis, rows = forward axis)
            rows_out.append(dict(patch_id=f"s1_{row['run']}_{int(row['unit']):05d}", status='ok', ncc=round(float(v1), 3),
                                 uniqueness=round(float(v1 / max(v2, 1e-3)), 2), off_left_m=round(-float(off[0]), 3), off_fwd_m=round(-float(off[1]), 3),
                                 off_m=round(float(np.hypot(*off)), 3), window_t0=w['t0']))
            if len(examples) < 8:
                y0, x0 = loc[1], loc[0]; mcrop = mw[y0:y0 + n, x0:x0 + n]
                examples.append(np.hstack([cv2.resize(bev, (200, 200)), cv2.resize(mcrop, (200, 200)), cv2.resize(mw[int(SEARCH / RES):int(SEARCH / RES) + n, int(SEARCH / RES):int(SEARCH / RES) + n], (200, 200))]))
    ok = [r for r in rows_out if r['status'] == 'ok']; clear = [r for r in ok if r['ncc'] >= 0.3 and r['uniqueness'] >= 1.2]
    offs = np.array([r['off_m'] for r in clear]) if clear else np.array([np.nan])
    summ = dict(sampled=len(rows_out), compared=len(ok), clear_matches=len(clear),
                offset_m_median=round(float(np.median(offs)), 3), offset_m_p75=round(float(np.percentile(offs, 75)), 3), offset_m_p90=round(float(np.percentile(offs, 90)), 3),
                share_clear_within_0p3m=round(float(np.mean(offs <= 0.3)), 3), share_clear_within_0p75m=round(float(np.mean(offs <= 0.75)), 3))
    json.dump(dict(summary=summ, rows=rows_out), open(OUT / 'bev_check.json', 'w'), indent=1)
    if examples:
        cv2.imwrite(str(OUT / 'bev_check_examples.jpg'), np.vstack(examples))
    print(json.dumps(summ, indent=1))


if __name__ == '__main__':
    main()

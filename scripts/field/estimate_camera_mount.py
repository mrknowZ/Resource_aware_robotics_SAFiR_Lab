#!/usr/bin/env python3
"""Estimate the D435 mount (height, pitch, roll) of ONE session from its own straight-drive frames, by decomposing the
ground-plane homography between frames 0.4 s apart (method of 2026-10-10, knowledge base data_pipeline.md).
Labels are never used. REAL data; light compute (ORB + RANSAC per pair).

For each pair: RANSAC homography on ORB matches in the lower image (ground); cv2.decomposeHomographyMat → choose the
solution whose plane normal is closest to "up" in the optical frame; height = odometry distance travelled / |t|;
tilt from the normal. Medians over pairs are written to a jackal_d435_mount/v1 file with status "estimated".
Forward offset 0.20 m, lateral 0, yaw 0 are assumptions (not identifiable here).
Usage: estimate_camera_mount.py --tables DIR --media DIR --out JSON [--pairs 400] [--session NAME]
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
import gzip
import json
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_outdoor_patch_labels import read_table  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--tables', required=True); ap.add_argument('--media', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--pairs', type=int, default=400); ap.add_argument('--session', default='')
    add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs([a.out], overwrite=a.overwrite)
    info = read_table(Path(a.tables) / 'sensors__camera_0__color__camera_info.csv.gz')
    K = np.array([[info['k.0'][0], 0, info['k.2'][0]], [0, info['k.4'][0], info['k.5'][0]], [0, 0, 1]])
    H_img = int(info['height'][0]); W_img = int(info['width'][0])
    od = read_table(Path(a.tables) / 'platform__odom.csv.gz'); ot = od['t']
    rows = list(csv.DictReader(gzip.open(Path(a.media) / 'd435_color_frames.csv.gz', 'rt')))
    jpg = Path(a.media) / 'color_jpg'; have = {int(p.stem) for p in jpg.glob('*.jpg')}
    rows = [r for r in rows if int(r['frame']) in have]; tt = np.array([float(r['t']) for r in rows])
    v = np.abs(np.interp(tt, ot, od['vx'])); wz = np.abs(np.interp(tt, ot, od['wz'])); cand = np.flatnonzero((v > 0.4) & (wz < 0.03))
    orb = cv2.ORB_create(2000); bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
    mask = np.zeros((H_img, W_img), np.uint8); mask[int(H_img * 0.625):, :] = 255
    Hs, Ps, Rs = [], [], []
    for i in cand[np.linspace(0, len(cand) - 1, min(len(cand), a.pairs * 4)).astype(int)]:
        j = np.searchsorted(tt, tt[i] + 0.4)
        if j >= len(tt) or abs(tt[j] - tt[i] - 0.4) > 0.08:
            continue
        g1 = cv2.imread(str(jpg / f"{int(rows[i]['frame']):06d}.jpg"), 0); g2 = cv2.imread(str(jpg / f"{int(rows[j]['frame']):06d}.jpg"), 0)
        k1, d1 = orb.detectAndCompute(g1, mask); k2, d2 = orb.detectAndCompute(g2, None)
        if d1 is None or d2 is None:
            continue
        mt = bf.match(d1, d2)
        if len(mt) < 40:
            continue
        p1 = np.float32([k1[m.queryIdx].pt for m in mt]); p2 = np.float32([k2[m.trainIdx].pt for m in mt])
        Hf, inl = cv2.findHomography(p1, p2, cv2.RANSAC, 1.5)
        if Hf is None or inl.sum() < 40:
            continue
        _, Rl, tl, nl = cv2.decomposeHomographyMat(Hf, K); best = None
        for R, t, n in zip(Rl, tl, nl):
            n = n.ravel(); t = t.ravel()
            if n[1] > -0.8:
                continue
            if best is None or -n[1] > best[0]:
                best = (-n[1], t, n)
        if best is None:
            continue
        _, t, n = best
        dist = np.hypot(np.interp(tt[j], ot, od['x']) - np.interp(tt[i], ot, od['x']), np.interp(tt[j], ot, od['y']) - np.interp(tt[i], ot, od['y']))
        Hs.append(dist / np.linalg.norm(t)); Ps.append(np.degrees(np.arctan2(n[2], -n[1]))); Rs.append(np.degrees(np.arctan2(n[0], -n[1])))
        if len(Hs) >= a.pairs:
            break
    Hs, Ps, Rs = map(np.array, (Hs, Ps, Rs))
    q = lambda v: [round(float(x), 3) for x in np.percentile(v, [25, 50, 75])]
    res = {'schema': 'jackal_d435_mount/v1', 'robot': 'j100_0751', 'camera': 'camera_0 colour (Intel RealSense D435)', 'status': 'estimated',
           'values': {'height_m': round(float(np.median(Hs)), 3), 'forward_offset_m': 0.20, 'lateral_offset_m': 0.0,
                      'mount_pitch_deg': round(-float(np.median(Ps)), 2), 'mount_roll_deg': round(float(np.median(Rs)), 2), 'mount_yaw_deg': 0.0},
           'uncertainty': {'height_m': round(float(np.subtract(*np.percentile(Hs, [75, 25])) / 1.35), 3), 'mount_pitch_deg': round(float(np.subtract(*np.percentile(Ps, [75, 25])) / 1.35), 2)},
           'provenance': {'session': a.session, 'method': 'homography decomposition, scripts/field/estimate_camera_mount.py', 'pairs': int(len(Hs)),
                          'height_iqr_m': q(Hs), 'tilt_up_iqr_deg': q(Ps), 'roll_iqr_deg': q(Rs),
                          'notes': 'NOT MEASURED. pitch sign: positive = down. forward/lateral/yaw assumed.'}}
    json.dump(res, open(a.out, 'w'), indent=1); print(json.dumps({k: res[k] for k in ('values',)} | {'pairs': len(Hs), 'height_iqr': q(Hs), 'tilt_up_iqr': q(Ps)}))


if __name__ == '__main__':
    main()

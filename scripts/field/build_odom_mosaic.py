#!/usr/bin/env python3
"""Stitch a drone video into a top-down map in the robot's ODOMETRY frame (one recording). REAL data, offline.

For every --every-th processed frame with a robot detection that PASSED the per-frame check (verify_robot_track.py
CSV, flag 0): the frame is rectified to a virtual nadir view (gimbal pitch, focal 2590 px at 3840, sign −1) and a
similarity odometry → rectified pixels is fitted from the robot's detections within ±--win s (chained with the
ground homographies) — the same geometry the patch cutter uses. Each map cell (--res m) inside the frame takes its
colour from the frame where that cell lies closest to the image centre; cells within --robot-clear m of the robot at
that frame's time are never taken from it (the robot never appears in the map).

Output: OUT.npz (rgb uint8 [H, W, 3], valid bool, x0, y0, res, cells' source frame) and OUT.jpg (preview).
The map is only as good as the odometry: wheel odometry drifts slowly, so distant parts of a long recording can be
offset by decimetres. People may appear (they move); inspect the preview.

Usage: build_odom_mosaic.py --video V --telemetry CSV --track NPZ --clock JSON --odom TABLE --check CSV --out PREFIX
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

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_outdoor_patch_labels import read_table  # noqa: E402
from cut_drone_patches import fit_similarity  # noqa: E402


def frame_mappings(trk, tel, off, od, chk, every, win, focal_px):
    """{video frame: (M, c0, inverse rectification, px per m, robot odometry position)} for every `every`-th processed
    frame whose robot detection passed the per-frame check. Odometry (x, y) -> track pixels:
    rectified = M[:, :2] @ (xy - c0) + M[:, 2];  track px = inverse_rectification(rectified)."""
    fr = trk['frame']; gp = tel['gimbal_pitch_deg'][fr]; found = trk['found'].astype(bool) & (gp <= -60)
    Hp = trk['H_to_prev']; t = tel['t_drone_s'][fr] + off
    tw, th = float(trk['width']), float(trk['height']); ft = focal_px * tw / float(trk['full_width'])
    K = np.array([[ft, 0, tw / 2], [0, ft, th / 2], [0, 0, 1.0]]); Ki = np.linalg.inv(K)
    ot = od['t']; pos = lambda tt: np.c_[np.interp(tt, ot, od['x']), np.interp(tt, ot, od['y'])]
    rob = np.c_[trk['cx'], trk['cy']]; n = len(fr)
    maps = {}
    for i in range(0, n, every):
        if not found[i] or chk.get(int(fr[i]), 1):
            continue
        d = np.radians(-(-90.0 - gp[i])); R = np.array([[1, 0, 0], [0, np.cos(d), -np.sin(d)], [0, np.sin(d), np.cos(d)]])
        Rr = K @ R @ Ki
        src, dst = [pos(np.array([t[i]]))[0]], [rob[i]]
        for direction in (-1, 1):
            H = np.eye(3); j = i
            while 0 <= j + direction < n and abs(t[j + direction] - t[i]) <= win:
                step = Hp[j] if direction < 0 else Hp[j + 1]
                if not np.isfinite(step).all():
                    break
                H = H @ (np.linalg.inv(step) if direction < 0 else step); j += direction
                if found[j] and (j % 4 == 0):
                    q = H @ np.r_[rob[j], 1]; dst.append(q[:2] / q[2]); src.append(pos(np.array([t[j]]))[0])
        src, dst = np.array(src), np.array(dst)
        if len(src) < 8 or np.ptp(src, 0).max() < 0.8:
            continue
        q = np.c_[dst, np.ones(len(dst))] @ Rr.T; dstr = q[:, :2] / q[:, 2:3]
        c0 = src.mean(0); M, rms, _ = fit_similarity(src - c0, dstr)
        s = float(np.hypot(*M[:, 0]))
        if rms / s > 0.10:
            continue
        maps[int(fr[i])] = (M, c0, np.linalg.inv(Rr), s, pos(np.array([t[i]]))[0])
    return maps


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for k in ('video', 'telemetry', 'track', 'clock', 'odom', 'check', 'out'):
        ap.add_argument('--' + k, required=True)
    ap.add_argument('--res', type=float, default=0.0125); ap.add_argument('--every', type=int, default=24)
    ap.add_argument('--win', type=float, default=2.0); ap.add_argument('--focal-px', type=float, default=2590.0)
    ap.add_argument('--robot-clear', type=float, default=0.8); ap.add_argument('--work-width', type=int, default=1280)
    ap.add_argument('--margin', type=float, default=0.05, help='ignore this fraction of the image at each border')
    ap.add_argument('--max-dist', type=float, default=4.0, help='only paint cells within this distance (m) of the robot: '
                    'each frame is aligned from a few metres of robot track, so far cells drift (a boardwalk appeared '
                    'twice, ~11 m apart, with no limit)')
    add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs([a.out + '.npz', a.out + '.jpg'], overwrite=a.overwrite)
    trk = np.load(a.track); tel = np.genfromtxt(a.telemetry, delimiter=',', names=True)
    off = json.load(open(a.clock))['offset_s']; od = read_table(a.odom)
    chk = {int(r['frame']): int(r['flag']) for r in csv.DictReader(open(a.check))}
    fr = trk['frame']; gp = tel['gimbal_pitch_deg'][fr]; found = trk['found'].astype(bool) & (gp <= -60)
    Hp = trk['H_to_prev']; okH = np.isfinite(Hp).all(axis=(1, 2)); t = tel['t_drone_s'][fr] + off
    tw, th = float(trk['width']), float(trk['height']); ft = a.focal_px * tw / float(trk['full_width'])
    K = np.array([[ft, 0, tw / 2], [0, ft, th / 2], [0, 0, 1.0]]); Ki = np.linalg.inv(K)
    ot = od['t']; pos = lambda tt: np.c_[np.interp(tt, ot, od['x']), np.interp(tt, ot, od['y'])]
    rob = np.c_[trk['cx'], trk['cy']]; n = len(fr); sc = a.work_width / tw
    maps = frame_mappings(trk, tel, off, od, chk, a.every, a.win, a.focal_px)
    tw, th = float(trk['width']), float(trk['height']); sc = a.work_width / tw
    print(f'{len(maps)} frames with a mapping', flush=True)
    # 2) footprints -> map extent
    W0 = tw * sc; H0 = th * sc; mg = a.margin
    corners = np.array([[mg * tw, mg * th], [(1 - mg) * tw, mg * th], [(1 - mg) * tw, (1 - mg) * th], [mg * tw, (1 - mg) * th]])
    foot = {}
    for f, (M, c0, Rri, s, rp) in maps.items():
        Rr = np.linalg.inv(Rri); q = np.c_[corners, np.ones(4)] @ Rr.T; cr = q[:, :2] / q[:, 2:3]
        foot[f] = (cr - M[:, 2]) @ np.linalg.inv(M[:, :2]).T + c0          # rectified px -> odometry m
    allc = np.vstack(list(foot.values())); x0, y0 = allc.min(0) - 1; x1, y1 = allc.max(0) + 1
    Wm, Hm = int(np.ceil((x1 - x0) / a.res)), int(np.ceil((y1 - y0) / a.res))
    print(f'map {Wm} x {Hm} cells at {a.res} m ({(x1 - x0):.0f} x {(y1 - y0):.0f} m)', flush=True)
    rgb = np.zeros((Hm, Wm, 3), np.uint8); best = np.full((Hm, Wm), np.inf, np.float32); src_f = np.full((Hm, Wm), -1, np.int32)
    # 3) decode frames sequentially and paint
    cap = cv2.VideoCapture(a.video); want = sorted(maps); pos_v = want[0]; cap.set(cv2.CAP_PROP_POS_FRAMES, pos_v)
    ws = set(want)
    while pos_v <= want[-1]:
        if not cap.grab():
            break
        if pos_v in ws:
            ok, img = cap.retrieve(); img = cv2.resize(img, (int(W0), int(round(H0))), interpolation=cv2.INTER_AREA)
            M, c0, Rri, s, rp = maps[pos_v]; fp = foot[pos_v]
            cx0, cy0 = np.floor((fp.min(0) - [x0, y0]) / a.res).astype(int); cx1, cy1 = np.ceil((fp.max(0) - [x0, y0]) / a.res).astype(int)
            cx0, cy0 = max(cx0, 0), max(cy0, 0); cx1, cy1 = min(cx1, Wm), min(cy1, Hm)
            gx, gy = np.meshgrid(x0 + (np.arange(cx0, cx1) + 0.5) * a.res, y0 + (np.arange(cy0, cy1) + 0.5) * a.res)
            P = np.c_[gx.ravel(), gy.ravel()]
            rr = (P - c0) @ M[:, :2].T + M[:, 2]; q = np.c_[rr, np.ones(len(rr))] @ Rri.T; uv = q[:, :2] / q[:, 2:3]
            u, v = uv[:, 0] * sc, uv[:, 1] * sc
            inside = (u > mg * W0) & (u < (1 - mg) * W0) & (v > mg * H0) & (v < (1 - mg) * H0)
            dr = np.hypot(P[:, 0] - rp[0], P[:, 1] - rp[1])
            inside &= (dr > a.robot_clear) & (dr < a.max_dist)
            score = dr / a.max_dist                                     # prefer cells close to the robot (best aligned)
            sub_best = best[cy0:cy1, cx0:cx1].ravel()
            take = inside & (score < sub_best)
            if take.any():
                col = cv2.remap(img, u.reshape(gx.shape).astype(np.float32), v.reshape(gx.shape).astype(np.float32),
                                cv2.INTER_LINEAR).reshape(-1, 3)
                sb = rgb[cy0:cy1, cx0:cx1].reshape(-1, 3); sb[take] = col[take]; rgb[cy0:cy1, cx0:cx1] = sb.reshape(cy1 - cy0, cx1 - cx0, 3)
                sub_best[take] = score[take]; best[cy0:cy1, cx0:cx1] = sub_best.reshape(cy1 - cy0, cx1 - cx0)
                sf = src_f[cy0:cy1, cx0:cx1].ravel(); sf[take] = pos_v; src_f[cy0:cy1, cx0:cx1] = sf.reshape(cy1 - cy0, cx1 - cx0)
        pos_v += 1
    valid = np.isfinite(best)
    np.savez_compressed(a.out + '.npz', rgb=rgb, valid=valid, x0=x0, y0=y0, res=a.res, source_frame=src_f)
    k = max(1, int(round(0.05 / a.res)))                                # preview at 5 cm
    prev = cv2.resize(rgb, (Wm // k, Hm // k), interpolation=cv2.INTER_AREA)
    cv2.imwrite(a.out + '.jpg', cv2.flip(prev, 0), [cv2.IMWRITE_JPEG_QUALITY, 85])   # north (+y) up
    print(f'valid cells {valid.mean():.3f}; wrote {a.out}.npz/.jpg')


if __name__ == '__main__':
    main()

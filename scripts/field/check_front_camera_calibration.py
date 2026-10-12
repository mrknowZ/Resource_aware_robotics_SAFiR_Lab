#!/usr/bin/env python3
"""Validate one or more D435 mount calibrations on REAL session-3 frames (read-only; nothing is modified).

For each --calib file (front_camera_model.py format; estimated or measured):
 1. GRID: a flat-ground grid (forward 2–8 m every 1 m, lateral ±2 m every 0.5 m) projected onto --n-frames moving,
    straight frames spread over the recording. Calibrations are drawn in different colours on the same image.
 2. BEV vs DRONE: for --n-patches dataset patches, the drone patch next to the front-camera BEV patch cut with each
    calibration (nearest view 2–5 m ahead).
 3. GROUND MOTION (numeric, independent of the drone): for --pairs straight frame pairs 0.4 s apart, a RANSAC ground
    homography from ORB matches (lower image) is compared with the homography PREDICTED by the calibration and the
    odometry/IMU motion (plane z = 0). Score = median reprojection error (px) of the matched ground points.
    A correct calibration gives a low error. The score is reported per calibration; lower is better.
Output: OUT/grid_overlay.jpg, OUT/bev_vs_drone.jpg, OUT/calibration_check.json.

Usage: check_front_camera_calibration.py --calib A.json [B.json ...] --dataset DATASET_JSON --labels CSV [CSV]
       --tables DIR [DIR] --media DIR [DIR] --out DIR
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
from front_camera_model import camera_pose, load_calib, project  # noqa: E402

COLS = [(0, 255, 255), (255, 0, 255), (0, 255, 0), (255, 128, 0)]


class Rec:
    def __init__(self, tdir, mdir):
        info = read_table(Path(tdir) / 'sensors__camera_0__color__camera_info.csv.gz')
        self.K = np.array([[info['k.0'][0], 0, info['k.2'][0]], [0, info['k.4'][0], info['k.5'][0]], [0, 0, 1]])
        self.W, self.H = int(info['width'][0]), int(info['height'][0])
        od = read_table(Path(tdir) / 'platform__odom.csv.gz'); im = read_table(Path(tdir) / 'sensors__imu_0__data.csv.gz')
        q = (im['qx'], im['qy'], im['qz'], im['qw']) if 'qx' in im else tuple(im['orientation.' + c] for c in 'xyzw')
        self.roll = np.arctan2(2 * (q[3] * q[0] + q[1] * q[2]), 1 - 2 * (q[0] ** 2 + q[1] ** 2))
        self.pitch = np.arcsin(np.clip(2 * (q[3] * q[1] - q[2] * q[0]), -1, 1)); self.it = im['t']
        self.od = od; self.yaw = np.unwrap(od['yaw'])
        idx = list(csv.DictReader(gzip.open(Path(mdir) / 'd435_color_frames.csv.gz', 'rt')))
        self.jpg = Path(mdir) / 'color_jpg'; have = {int(p.stem) for p in self.jpg.glob('*.jpg')}
        self.fr = np.array([int(r['frame']) for r in idx if int(r['frame']) in have]); self.ft = np.array([float(r['t']) for r in idx if int(r['frame']) in have])

    def pose(self, t):
        o = self.od
        return (np.interp(t, o['t'], o['x']), np.interp(t, o['t'], o['y']), np.interp(t, o['t'], self.yaw),
                np.interp(t, self.it, self.roll), np.interp(t, self.it, self.pitch))

    def img(self, f):
        return cv2.imread(str(self.jpg / f'{f:06d}.jpg'))

    def straight(self):
        v = np.abs(np.interp(self.ft, self.od['t'], self.od['vx'])); w = np.abs(np.interp(self.ft, self.od['t'], self.od['wz']))
        return np.flatnonzero((v > 0.4) & (w < 0.03))


def ground_H(K, cal, pose):
    Rc, C = camera_pose(cal, *pose); Rt = Rc.T
    return K @ np.c_[Rt[:, 0], Rt[:, 1], -Rt @ C]                # world plane (x, y, 1) -> pixel


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--calib', nargs='+', required=True); ap.add_argument('--dataset', required=True)
    ap.add_argument('--labels', nargs='+', required=True); ap.add_argument('--tables', nargs='+', required=True)
    ap.add_argument('--media', nargs='+', required=True); ap.add_argument('--out', required=True, type=Path)
    ap.add_argument('--n-frames', type=int, default=6); ap.add_argument('--n-patches', type=int, default=10)
    ap.add_argument('--pairs', type=int, default=150); ap.add_argument('--gap-s', type=float, default=0.4)
    add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs([a.out], overwrite=a.overwrite); a.out.mkdir(parents=True, exist_ok=True)
    cals = [(Path(p).stem, *load_calib(p)[:2]) for p in a.calib]
    recs = [Rec(t, m) for t, m in zip(a.tables, a.media)]; rng = np.random.default_rng(0)
    result = dict(calibrations={n: dict(values=c, status=s) for n, c, s in cals})
    # 1. grid overlay
    tiles = []
    for r in recs:
        st = r.straight()
        for k in st[np.linspace(0, len(st) - 1, a.n_frames // len(recs)).astype(int)]:
            img = r.img(r.fr[k]); pose = r.pose(r.ft[k])
            for ci, (name, cal, _) in enumerate(cals):
                x, y, yaw = pose[:3]; c, s = np.cos(yaw), np.sin(yaw)
                lines = [[(f, l) for l in np.linspace(-2, 2, 30)] for f in range(2, 9)] + [[(f, l) for f in np.linspace(2, 8, 30)] for l in np.arange(-2, 2.01, 0.5)]
                Rc, C = camera_pose(cal, *pose)
                for ln in lines:
                    G = np.array([[x + c * f - s * l, y + s * f + c * l, 0.0] for f, l in ln])
                    uv, z = project(r.K, Rc, C, G)
                    if (z > 0).all():
                        cv2.polylines(img, [uv.astype(np.int32)], False, COLS[ci % len(COLS)], 1, cv2.LINE_AA)
                cv2.putText(img, name[:40], (5, 18 + 18 * ci), cv2.FONT_HERSHEY_SIMPLEX, 0.45, COLS[ci % len(COLS)], 1)
            tiles.append(img)
    while len(tiles) % 2:
        tiles.append(np.zeros_like(tiles[0]))
    cv2.imwrite(str(a.out / 'grid_overlay.jpg'), np.vstack([np.hstack(tiles[i:i + 2]) for i in range(0, len(tiles), 2)]))
    # 2. BEV vs drone
    D = json.load(open(a.dataset)); dbase = Path(a.dataset).parent
    lab = {}
    for lp in a.labels:
        for r_ in csv.DictReader(open(lp)):
            lab[f"{r_['session']}_{r_['run']}_{int(r_['unit']):05d}"] = r_
    samples = [D['samples'][i] for i in rng.choice(len(D['samples']), a.n_patches, replace=False)]
    n = 128; axv = (np.arange(n) + 0.5) / n * 1.5 - 0.75; right, down = np.meshgrid(axv, axv); fwd, left = -down, -right
    rows = []
    for s_ in samples:
        L = lab[s_['patch_id']]; r = recs[0] if s_['patch_id'].startswith('s3r1') else recs[-1]
        px, py, pyaw, t0 = float(L['x']), float(L['y']), float(L['yaw']), float(L['t_start'])
        c, s = np.cos(pyaw), np.sin(pyaw); G = np.c_[px + c * fwd.ravel() - s * left.ravel(), py + s * fwd.ravel() + c * left.ravel(), np.zeros(n * n)]
        row = [cv2.resize(cv2.imread(str(dbase / s_['image'])), (n, n))]
        cand = np.flatnonzero((r.ft < t0) & (r.ft > t0 - 20))
        best = None
        for k in cand[::-1]:
            d = np.hypot(np.interp(r.ft[k], r.od['t'], r.od['x']) - px, np.interp(r.ft[k], r.od['t'], r.od['y']) - py)
            if 2.5 <= d <= 4.0:
                best = k; break
        for name, cal, _ in cals:
            tile = np.zeros((n, n, 3), np.uint8)
            if best is not None:
                Rc, C = camera_pose(cal, *r.pose(r.ft[best])); uv, z = project(r.K, Rc, C, G)
                if (z > 0).all():
                    tile = cv2.remap(r.img(r.fr[best]), uv[:, 0].reshape(n, n).astype(np.float32), uv[:, 1].reshape(n, n).astype(np.float32), cv2.INTER_LINEAR)
            row.append(tile)
        rows.append(np.hstack(row))
    hdr = np.full((20, rows[0].shape[1], 3), 255, np.uint8)
    for i, t in enumerate(['drone'] + [n_[:18] for n_, _, _ in cals]):
        cv2.putText(hdr, t, (4 + 128 * i, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (0, 0, 0), 1)
    cv2.imwrite(str(a.out / 'bev_vs_drone.jpg'), np.vstack([hdr] + rows))
    # 3. ground-motion check
    orb = cv2.ORB_create(1500); bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True); pairs = []
    for r in recs:
        st = r.straight()
        for k in st[np.linspace(0, len(st) - 1, min(len(st), a.pairs * 3 // len(recs))).astype(int)]:
            j = np.searchsorted(r.ft, r.ft[k] + a.gap_s)
            if j >= len(r.ft) or abs(r.ft[j] - r.ft[k] - a.gap_s) > 0.08:
                continue
            g1, g2 = cv2.cvtColor(r.img(r.fr[k]), cv2.COLOR_BGR2GRAY), cv2.cvtColor(r.img(r.fr[j]), cv2.COLOR_BGR2GRAY)
            m = np.zeros_like(g1); m[300:] = 255
            k1, d1 = orb.detectAndCompute(g1, m); k2, d2 = orb.detectAndCompute(g2, None)
            if d1 is None or d2 is None:
                continue
            mt = bf.match(d1, d2)
            if len(mt) < 30:
                continue
            p1 = np.float32([k1[x.queryIdx].pt for x in mt]); p2 = np.float32([k2[x.trainIdx].pt for x in mt])
            Hf, inl = cv2.findHomography(p1, p2, cv2.RANSAC, 2.0)
            if Hf is None or inl.sum() < 25:
                continue
            inl = inl.ravel().astype(bool); pairs.append((r, p1[inl], p2[inl], r.pose(r.ft[k]), r.pose(r.ft[j])))
            if len(pairs) >= a.pairs:
                break
    motion = {}
    for name, cal, _ in cals:
        errs = []
        for r, p1, p2, q1, q2 in pairs:
            Hp = ground_H(r.K, cal, q2) @ np.linalg.inv(ground_H(r.K, cal, q1))
            pr = cv2.perspectiveTransform(p1[None], Hp)[0]; errs.append(float(np.median(np.hypot(*(pr - p2).T))))
        motion[name] = dict(pairs=len(errs), median_reproj_px=float(np.median(errs)), p75_reproj_px=float(np.percentile(errs, 75)))
    result['ground_motion_check'] = motion
    json.dump(result, open(a.out / 'calibration_check.json', 'w'), indent=1); print(json.dumps(result, indent=1))


if __name__ == '__main__':
    main()

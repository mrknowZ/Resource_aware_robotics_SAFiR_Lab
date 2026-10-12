#!/usr/bin/env python3
"""Front-camera (UGV, D435) bird's-eye-view patches at the SAME ground spots as the drone patches. REAL, offline.

Paper §III-B: flat-ground assumption, camera-to-robot extrinsics from calibration, robot roll/pitch per frame from the
IMU. Here the mount (height, pitch, roll, forward offset) comes from --calib (calibrate_front_camera_motion.py /
homography decomposition; the mount was not recorded). For each drone-dataset patch (centre x, y and robot heading
from its label; odometry frame), frames are taken from the time BEFORE the robot reaches the patch, when the patch centre
is --min-dist … --max-dist ahead of the camera. Each 1.5 m × 1.5 m ground square (top = robot forward at the patch,
as the drone patches) is projected into the frame and resampled to --pixels px. A view is kept only if the whole
square is in the image and below the horizon margin. Each view stores its camera distance (paper Fig. 3 uses it).

Output: OUT/patches_front/*.png and OUT/front_views.json {patch_id: [{image, frame, t, distance_m}, …]}.
Usage: cut_front_camera_patches.py --dataset DATASET_JSON --labels CSV [CSV] --tables DIR [DIR] --media DIR [DIR]
       --calib JSON --out DIR [--max-views 4]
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
from front_camera_model import camera_pose, load_calib  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--dataset', required=True); ap.add_argument('--labels', nargs='+', required=True)
    ap.add_argument('--tables', nargs='+', required=True); ap.add_argument('--media', nargs='+', required=True)
    ap.add_argument('--calib', required=True); ap.add_argument('--out', required=True, type=Path)
    ap.add_argument('--patch-m', type=float, default=1.5); ap.add_argument('--pixels', type=int, default=128)
    ap.add_argument('--min-dist', type=float, default=1.0); ap.add_argument('--max-dist', type=float, default=10.0)
    ap.add_argument('--max-views', type=int, default=4, help='per distance band (≤5 m and >5 m) and patch')
    ap.add_argument('--frame-step', type=int, default=3, help='use every n-th camera frame (30 fps)')
    add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs([a.out / 'front_views.json', a.out / 'patches_front'], overwrite=a.overwrite)
    if not len(a.labels) == len(a.tables) == len(a.media):
        ap.error('--labels, --tables and --media must contain equal numbers of session inputs')
    cal, cal_status, cal_raw = load_calib(a.calib)          # all six mount values (front_camera_model.py)
    D = json.load(open(a.dataset)); want = {s['patch_id'] for s in D['samples']}
    a.out.mkdir(parents=True, exist_ok=True); (a.out / 'patches_front').mkdir(exist_ok=True)
    n = a.pixels; axv = (np.arange(n) + 0.5) / n * a.patch_m - a.patch_m / 2
    right, down = np.meshgrid(axv, axv); fwd, left = -down, -right
    out = {}; stats = dict(patches=0, with_view=0, views=0)
    for lab_path, tdir, mdir in zip(a.labels, a.tables, a.media):
        info = read_table(Path(tdir) / 'sensors__camera_0__color__camera_info.csv.gz')
        K = np.array([[info['k.0'][0], 0, info['k.2'][0]], [0, info['k.4'][0], info['k.5'][0]], [0, 0, 1]])
        W, H = int(info['width'][0]), int(info['height'][0])
        od = read_table(Path(tdir) / 'platform__odom.csv.gz'); im = read_table(Path(tdir) / 'sensors__imu_0__data.csv.gz')
        q = (im['qx'], im['qy'], im['qz'], im['qw']) if 'qx' in im else tuple(im['orientation.' + c] for c in 'xyzw')
        roll = np.arctan2(2 * (q[3] * q[0] + q[1] * q[2]), 1 - 2 * (q[0] ** 2 + q[1] ** 2))
        pitch = np.arcsin(np.clip(2 * (q[3] * q[1] - q[2] * q[0]), -1, 1))
        ot = od['t']; yaw_u = np.unwrap(od['yaw'])
        idx = list(csv.DictReader(gzip.open(Path(mdir) / 'd435_color_frames.csv.gz', 'rt')))
        jpg = Path(mdir) / 'color_jpg'; have = {int(p.stem) for p in jpg.glob('*.jpg')}
        fr = np.array([int(r['frame']) for r in idx if int(r['frame']) in have]); ft = np.array([float(r['t']) for r in idx if int(r['frame']) in have])
        keep = np.arange(len(fr)) % a.frame_step == 0; fr, ft = fr[keep], ft[keep]
        # camera centre and rotation per frame
        cx = np.interp(ft, ot, od['x']); cy = np.interp(ft, ot, od['y']); cyaw = np.interp(ft, ot, yaw_u)
        crl = np.interp(ft, im['t'], roll); cpt = np.interp(ft, im['t'], pitch)
        labs = [r for r in csv.DictReader(open(lab_path)) if f"{r['session']}_{r['run']}_{int(r['unit']):05d}" in want]
        cache = {}
        for r in labs:
            pid = f"{r['session']}_{r['run']}_{int(r['unit']):05d}"; stats['patches'] += 1
            px, py, pyaw = float(r['x']), float(r['y']), float(r['yaw']); t0 = float(r['t_start'])
            c, s = np.cos(pyaw), np.sin(pyaw)
            G = np.c_[px + c * fwd.ravel() - s * left.ravel(), py + s * fwd.ravel() + c * left.ravel(), np.zeros(n * n)]
            cand = np.flatnonzero((ft < t0) & (ft > t0 - 30))
            d = np.hypot(cx[cand] - px, cy[cand] - py)
            cand = cand[(d >= a.min_dist) & (d <= a.max_dist + 1.0)]
            # spread views over distance: one candidate frame per 0.5 m distance bin (nearest frames are kept first)
            dd = np.hypot(cx[cand] - px, cy[cand] - py); bins = np.floor(dd / 0.5).astype(int); seen_bin = set(); spread = []
            for k, b in zip(cand[::-1], bins[::-1]):
                if b not in seen_bin:
                    seen_bin.add(b); spread.append(k)
            cand = np.array(spread[::-1], int)
            views = {'near': [], 'far': []}
            for k in cand[::-1]:                                     # closest in time first
                Rc, C = camera_pose(cal, cx[k], cy[k], cyaw[k], crl[k], cpt[k])
                Xc = (G - C) @ Rc                                     # world -> optical (Rc^T (G - C))
                if (Xc[:, 2] <= 0.3).any():
                    continue
                uv = Xc[:, :2] / Xc[:, 2:3] * [K[0, 0], K[1, 1]] + [K[0, 2], K[1, 2]]
                if uv[:, 0].min() < 1 or uv[:, 1].min() < 1 or uv[:, 0].max() > W - 2 or uv[:, 1].max() > H - 2:
                    continue
                dist = float(np.hypot(*(np.array([px, py]) - C[:2])) - 0.0)
                band = 'near' if dist <= 5.0 else 'far'
                if dist > a.max_dist or len(views[band]) >= a.max_views:
                    continue
                if fr[k] not in cache:
                    cache.clear(); cache[fr[k]] = cv2.imread(str(jpg / f'{fr[k]:06d}.jpg'))
                img = cache[fr[k]]
                patch = cv2.remap(img, uv[:, 0].reshape(n, n).astype(np.float32), uv[:, 1].reshape(n, n).astype(np.float32), cv2.INTER_LINEAR)
                fn = f'patches_front/{pid}_c{fr[k]:06d}.png'; cv2.imwrite(str(a.out / fn), patch)
                views[band].append(dict(image=fn, frame=int(fr[k]), t=round(float(ft[k]), 3), distance_m=round(dist, 2),
                                        rows_px=round(float(uv[:, 1].max() - uv[:, 1].min()), 1)))
                if all(len(v) >= a.max_views for v in views.values()):
                    break
            allv = views['near'] + views['far']
            if allv:
                out[pid] = allv; stats['with_view'] += 1; stats['views'] += len(allv)
    json.dump(dict(calib=cal, calib_status=cal_status, calib_file=str(a.calib), settings=vars(a) | {'out': str(a.out)}, views=out), open(a.out / 'front_views.json', 'w'), default=str)
    print(json.dumps(stats))


if __name__ == '__main__':
    main()

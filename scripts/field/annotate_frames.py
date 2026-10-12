#!/usr/bin/env python3
"""Every frame of the session-3 videos, annotated, so a person can see where each patch comes from. REAL data.

front <rec>  (s3r1 / s3r2): every saved D435 colour frame. Every label patch whose centre is 1.9–6 m ahead and
             within 2.5 m sideways is drawn as its 1.5 m ground square projected into the image (D435 mount derived
             from depth, config/field/camera/j100_0751_d435_mount_DEPTH_20261011.json):
               GREEN  = this frame is a view of that patch in the front dataset (datasets/20261011_jackal_front_s123);
               ORANGE = the patch is visible here but this frame is not used.
             Label: patch number, Mz, distance. Header: frame, robot-clock time, speed, surface under the robot.
drone <video> (0016 / 0022): every frame of the DJI video, resized to 1280 px wide (the cutter's working width).
             Robot detection (step-1 track) = red cross; every ACCEPTED patch view cut from this frame = green
             outline (thick = the patch's canonical image) with its patch number; header: frame, video time.
Drawing has no GPU path; frames are processed in parallel on the CPU (--workers).
Output: datasets/20261011_annotated_frames/<front_s3r1|front_s3r2|drone_0016|drone_0022>/<frame>.jpg
Usage: annotate_frames.py front s3r1 | drone 0016 [--workers 40]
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
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_outdoor_patch_labels import read_table  # noqa: E402
from front_camera_model import camera_pose, load_calib  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT / 'datasets/20261011_annotated_frames'
FS = ROOT / 'datasets/field/20261007_jackal_outdoor_s3'
FRONT = {'s3r1': (FS / '20261007T212358Z_j100_0751_s3_clean_v1', ROOT / 'results/20261008_jackal_s3_drone_patches/labels_smooth05/s3r1_patch_1p5m.csv'),
         's3r2': (FS / '20261007T220054Z_j100_0751_s3_clean_v1', ROOT / 'results/20261008_jackal_s3_drone_patches/labels_smooth05/s3r2_patch_1p5m.csv')}
DRONE = {'0016': ('experiments/20261007_jackal_outdoor_s3/drone/DJI_20261007172955_0016_D.MP4', 'experiments/20261007_jackal_outdoor_s3/drone/robot_track_0016_step1.npz'),
         '0022': ('experiments/20261007_jackal_outdoor_s3/drone/DJI_20261007180743_0022_D.MP4', 'experiments/20261007_jackal_outdoor_s3/drone/robot_track_0022_step1.npz')}
G = {}


def init_front(rec):
    base, lab = FRONT[rec]; tab, med = base / 'tables', base / 'media'
    info = read_table(tab / 'sensors__camera_0__color__camera_info.csv.gz')
    G['K'] = (float(info['k.0'][0]), float(info['k.4'][0]), float(info['k.2'][0]), float(info['k.5'][0]))
    G['od'] = read_table(tab / 'platform__odom.csv.gz'); im = read_table(tab / 'sensors__imu_0__data.csv.gz'); G['yaw'] = np.unwrap(G['od']['yaw'])
    q = (im['qx'], im['qy'], im['qz'], im['qw']); G['it'] = im['t']
    G['roll'] = np.arctan2(2 * (q[3] * q[0] + q[1] * q[2]), 1 - 2 * (q[0] ** 2 + q[1] ** 2)); G['pitch'] = np.arcsin(np.clip(2 * (q[3] * q[1] - q[2] * q[0]), -1, 1))
    G['cal'] = load_calib(ROOT / 'config/field/camera/j100_0751_d435_mount_DEPTH_20261011.json')[0]
    terr = {s['patch_id']: s['terrain'] for s in json.load(open(ROOT / 'datasets/20261010_jackal_s3_drone_v4/dataset.json'))['samples']}
    used = {}
    for s in json.load(open(ROOT / 'datasets/20261011_jackal_front_s123/dataset.json'))['samples']:
        if s['patch_id'].startswith(rec):
            for v in s['views']:
                used.setdefault(v['frame'], set()).add(s['patch_id'])
    G['used'] = used
    P = []
    for r in csv.DictReader(open(lab)):
        pid = f"{r['session']}_{r['run']}_{int(r['unit']):05d}"
        P.append((pid, float(r['x']), float(r['y']), float(r['yaw']), float(r['Mz']), terr.get(pid, '')))
    G['P'] = P; G['PX'] = np.array([[p[1], p[2]] for p in P]); G['med'] = med; G['rec'] = rec


def do_front(job):
    fr, t = job; med = G['med']; img = cv2.imread(str(med / 'color_jpg' / f'{fr:06d}.jpg'))
    if img is None:
        return 0
    od = G['od']; x, y, yw = (np.interp(t, od['t'], od['x']), np.interp(t, od['t'], od['y']), np.interp(t, od['t'], G['yaw']))
    v = float(np.interp(t, od['t'], od['vx'])); Rc, C = camera_pose(G['cal'], x, y, yw, np.interp(t, G['it'], G['roll']), np.interp(t, G['it'], G['pitch']))
    K = G['K']; c, s = np.cos(yw), np.sin(yw); d = G['PX'] - [x, y]; fwd = d[:, 0] * c + d[:, 1] * s; lat = -d[:, 0] * s + d[:, 1] * c
    near = np.flatnonzero((fwd > 1.9) & (fwd < 6) & (np.abs(lat) < 2.5)); used = G['used'].get(fr, set())
    j0 = int(np.argmin(np.hypot(*d.T))); here = G['P'][j0][5] if np.hypot(*d[j0]) < 1.5 else ''
    for k in near[np.argsort(-fwd[near])]:
        pid, px, py, pyaw, mz, _ = G['P'][k]; cp, sp = np.cos(pyaw), np.sin(pyaw); h = 0.75
        cor = np.array([[px + cp * a - sp * b, py + sp * a + cp * b, 0] for a, b in ((h, h), (h, -h), (-h, -h), (-h, h))])
        Xc = (cor - C) @ Rc
        if (Xc[:, 2] < 0.3).any():
            continue
        uv = (Xc[:, :2] / Xc[:, 2:3] * [K[0], K[1]] + [K[2], K[3]]).astype(np.int32); u = pid in used
        col = (0, 220, 0) if u else (0, 150, 255)
        if int(pid[-5:]) % 5 == 0 or u:          # draw every 5th patch (they overlap every 0.3 m) and every used one
            cv2.polylines(img, [uv], True, col, 2 if u else 1)
            cv2.putText(img, f"{int(pid[-5:])} Mz{mz:.2f} {fwd[k]:.1f}m", tuple(uv[1] + [2, -3]), 0, 0.33, col, 1)
    bar = np.full((34, img.shape[1], 3), 255, np.uint8)
    cv2.putText(bar, f"{G['rec']} frame {fr}  t {t:.2f}  speed {v:.2f} m/s  under robot: {here or '-'}  used views here: {len(used)}", (4, 14), 0, 0.42, (0, 0, 0), 1)
    cv2.putText(bar, 'GREEN = used as a front view of that patch   ORANGE = visible, not used   (square = 1.5 m ground patch, depth-derived mount)', (4, 29), 0, 0.36, (80, 80, 80), 1)
    cv2.imwrite(str(OUT / f"front_{G['rec']}" / f'{fr:06d}.jpg'), np.vstack([img, bar]), [cv2.IMWRITE_JPEG_QUALITY, 85]); return 1


def init_drone(vid):
    video, track = DRONE[vid]; G['video'] = str(ROOT / video); G['vid'] = vid
    z = np.load(ROOT / track); sc = 1280.0 / float(z['width'])
    G['trk'] = {int(f): (float(cx) * sc, float(cy) * sc) for f, ok, cx, cy in zip(z['frame'], z['found'], z['cx'], z['cy']) if ok}
    vj = json.load(open(ROOT / f'datasets/20261010_jackal_s3_drone_v4/views_{vid}.json')); views = {}
    for p in vj['patches']:
        for v in p['views']:
            if not v.get('reject') and v.get('corners_px'):
                views.setdefault(int(v['view_frame']), []).append((p['patch_id'], v['corners_px'], v.get('best', False)))
    G['views'] = views


def do_drone(rng_):
    a, b = rng_; cap = cv2.VideoCapture(G['video']); cap.set(cv2.CAP_PROP_POS_FRAMES, a); fps = cap.get(cv2.CAP_PROP_FPS) or 29.97; n = 0
    for f in range(a, b):
        ok, img = cap.read()
        if not ok:
            break
        img = cv2.resize(img, (1280, int(round(img.shape[0] * 1280 / img.shape[1]))), interpolation=cv2.INTER_AREA)
        for pid, cor, best in G['views'].get(f, []):
            p = np.array(cor, np.int32); cv2.polylines(img, [p], True, (0, 220, 0), 3 if best else 1)
            cv2.putText(img, pid.split('_', 1)[1], tuple(p[0] + [0, -4]), 0, 0.4, (0, 220, 0), 1)
        if f in G['trk']:
            cx, cy = map(int, G['trk'][f]); cv2.drawMarker(img, (cx, cy), (0, 0, 255), cv2.MARKER_CROSS, 24, 2)
        bar = np.full((34, img.shape[1], 3), 255, np.uint8)
        cv2.putText(bar, f"drone video {G['vid']} frame {f}  video time {f / fps:.2f} s  robot detected: {'yes' if f in G['trk'] else 'no'}  patches cut from this frame: {len(G['views'].get(f, []))}", (4, 14), 0, 0.45, (0, 0, 0), 1)
        cv2.putText(bar, 'RED CROSS = robot detected   GREEN = 1.5 m patch cut from this frame (thick = the patch image used for training)', (4, 29), 0, 0.4, (80, 80, 80), 1)
        cv2.imwrite(str(OUT / f"drone_{G['vid']}" / f'{f:06d}.jpg'), np.vstack([img, bar]), [cv2.IMWRITE_JPEG_QUALITY, 80]); n += 1
    return n


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('kind', choices=['front', 'drone']); ap.add_argument('which'); ap.add_argument('--workers', type=int, default=40)
    add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs([OUT / f'{a.kind}_{a.which}'], overwrite=a.overwrite)
    if a.kind == 'front':
        (OUT / f'front_{a.which}').mkdir(parents=True, exist_ok=True); init_front(a.which); med = G['med']
        ft = {int(r['frame']): float(r['t']) for r in csv.DictReader(gzip.open(med / 'd435_color_frames.csv.gz', 'rt'))}
        jobs = [(int(p.stem), ft[int(p.stem)]) for p in sorted((med / 'color_jpg').glob('*.jpg'))]
        with Pool(a.workers) as pool:
            n = sum(pool.imap_unordered(do_front, jobs, chunksize=64))
    else:
        (OUT / f'drone_{a.which}').mkdir(parents=True, exist_ok=True); init_drone(a.which)
        N = int(cv2.VideoCapture(G['video']).get(cv2.CAP_PROP_FRAME_COUNT)); w = min(a.workers, 24)
        edges = np.linspace(0, N, w + 1).astype(int)
        with Pool(w) as pool:
            n = sum(pool.map(do_drone, list(zip(edges[:-1], edges[1:]))))
    print(a.kind, a.which, n, 'frames ->', OUT)


if __name__ == '__main__':
    main()

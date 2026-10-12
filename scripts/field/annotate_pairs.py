#!/usr/bin/env python3
"""Pictures to check the drone / front training data by eye (887 paired patches, front re-cut with the depth mount).

  annotated/pair_sheets/<surface>_NN.jpg   24 pairs per sheet: drone patch | front patch (nearest view), id, Mz, Mω, Mp, distance
  annotated/front_frames/<patch>.jpg       the front frame of the training view with the projected 1.5 m square drawn
                                           (same projection as cut_front_camera_patches.py: depth mount, IMU roll/pitch)
  annotated/drone_frames/<patch>.jpg       hard link to the already annotated drone frame of the patch's training view
                                           (datasets/20261011_annotated_frames, made by annotate_frames.py; same drone patches)
Writes datasets/20261012_SAFIR_dataset/annotated/.
"""
import csv
import json
import os
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(Path(__file__).resolve().parent))
import front_camera_model as FCM  # noqa: E402
from build_outdoor_patch_labels import read_table  # noqa: E402

DS = ROOT / 'datasets/20261012_SAFIR_dataset'; P = DS / 'patches'; A = DS / 'annotated'
CAL = ROOT / 'config/field/camera/j100_0751_d435_mount_DEPTH_20261011.json'
TAB = {'s3r1': ROOT / 'datasets/field/20261007_jackal_outdoor_s3/20261007T212358Z_j100_0751_s3_clean_v1/tables',
       's3r2': ROOT / 'datasets/field/20261007_jackal_outdoor_s3/20261007T220054Z_j100_0751_s3_clean_v1/tables'}
VID = {0: 'drone_0016', 1: 'drone_0022'}


def put(img, txt, y, scale=0.45):
    cv2.putText(img, txt, (4, y), cv2.FONT_HERSHEY_SIMPLEX, scale, (0, 0, 0), 3, cv2.LINE_AA)
    cv2.putText(img, txt, (4, y), cv2.FONT_HERSHEY_SIMPLEX, scale, (255, 255, 255), 1, cv2.LINE_AA)


def main():
    Sd = {s['patch_id']: s for s in json.load(open(P / 'pair_drone/dataset.json'))['samples']}
    Sf = {s['patch_id']: s for s in json.load(open(P / 'pair_front/dataset.json'))['samples']}
    ids = sorted(Sf, key=lambda i: (Sf[i]['terrain'], i))
    # (a) pair sheets
    (A / 'pair_sheets').mkdir(parents=True, exist_ok=True)
    by = {}
    for i in ids:
        by.setdefault(Sf[i]['terrain'], []).append(i)
    for sur, L in by.items():
        for k in range(0, len(L), 24):
            cells = []
            for i in L[k:k + 24]:
                d = cv2.resize(cv2.imread(str(P / 'pair_drone' / Sd[i]['image'])), (192, 192)); f = cv2.resize(cv2.imread(str(P / 'pair_front' / Sf[i]['image'])), (192, 192))
                c = np.hstack([d, np.full((192, 4, 3), 255, np.uint8), f]); s = Sf[i]
                put(c, i.replace('_R1', ' R1').replace('_R2', ' R2'), 14); put(c, f"Mz {s['Mz']:.2f}  Mw {s['Momega']:.3f}", 32); put(c, f"Mp {s['E_batt_J']:.0f} J  front {s['views'][0]['distance_m']:.1f} m", 50)
                put(c, 'DRONE', 186); cv2.putText(c, 'FRONT', (200, 186), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1, cv2.LINE_AA)
                cells.append(np.pad(c, ((4, 4), (4, 4), (0, 0)), constant_values=40))
            while len(cells) % 4:
                cells.append(np.full_like(cells[0], 40))
            sheet = np.vstack([np.hstack(cells[r:r + 4]) for r in range(0, len(cells), 4)])
            head = np.full((40, sheet.shape[1], 3), 30, np.uint8); cv2.putText(head, f'{sur}: pairs {k + 1}-{min(k + 24, len(L))} of {len(L)}  (left drone, right front; same 1.5 m spot)', (8, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
            cv2.imwrite(str(A / 'pair_sheets' / f'{sur}_{k // 24 + 1:02d}.jpg'), np.vstack([head, sheet]), [cv2.IMWRITE_JPEG_QUALITY, 85])
    # (b) front frames with the projected square
    (A / 'front_frames').mkdir(parents=True, exist_ok=True); cal, _, _ = FCM.load_calib(CAL); n_b = 0
    for rec in ('s3r1', 's3r2'):
        T = TAB[rec]; info = read_table(T / 'sensors__camera_0__color__camera_info.csv.gz')
        K = np.array([[info['k.0'][0], 0, info['k.2'][0]], [0, info['k.4'][0], info['k.5'][0]], [0, 0, 1]])
        fr = {int(r['frame']): r for r in csv.DictReader(open(DS / 'front' / rec / 'frames.csv'))}
        sq = np.array([[-.75, -.75], [.75, -.75], [.75, .75], [-.75, .75]])
        for i in ids:
            if not i.startswith(rec):
                continue
            s = Sf[i]; v = s['views'][0]; r = fr.get(int(v['frame']))
            if r is None:
                continue
            img = cv2.imread(str(DS / 'front' / rec / r['image'])); x, y, h = s['xy_yaw']
            Rc, C = FCM.camera_pose(cal, float(r['x_m']), float(r['y_m']), float(r['yaw_rad']), np.radians(float(r['roll_deg'])), np.radians(float(r['pitch_deg'])))
            ch, sh = np.cos(h), np.sin(h); G = np.c_[x + ch * sq[:, 0] - sh * sq[:, 1], y + sh * sq[:, 0] + ch * sq[:, 1], np.zeros(4)]
            uv, z = FCM.project(K, Rc, C, G)
            if (z > 0).all():
                cv2.polylines(img, [uv.astype(np.int32)], True, (0, 255, 0), 2)
            put(img, f"{i}  {s['terrain']}  {v['distance_m']:.1f} m ahead  Mz {s['Mz']:.2f}  Mw {s['Momega']:.3f}", 470, 0.5)
            cv2.imwrite(str(A / 'front_frames' / f'{i}.jpg'), img, [cv2.IMWRITE_JPEG_QUALITY, 85]); n_b += 1
    # (c) drone frames: hard links to the existing annotated frames
    (A / 'drone_frames').mkdir(parents=True, exist_ok=True); n_c = 0
    for i in ids:
        best = [v for v in Sd[i].get('views', []) if v.get('best')] or Sd[i].get('views', [])[:1]
        if not best:
            continue
        src = ROOT / 'datasets/20261011_annotated_frames' / VID[int(best[0]['video'])] / f"{int(best[0]['view_frame']):06d}.jpg"
        dst = A / 'drone_frames' / f'{i}_f{int(best[0]["view_frame"]):06d}.jpg'
        if src.exists() and not dst.exists():
            os.link(src, dst); n_c += 1
    print(f'sheets {sum(len(range(0, len(L), 24)) for L in by.values())}, front frames {n_b}, drone frames {n_c}')


if __name__ == '__main__':
    main()

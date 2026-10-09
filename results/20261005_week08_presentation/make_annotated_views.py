#!/usr/bin/env python3
"""Annotated UAV and UGV images (simulation, Location D, run pgD_run02, gimballed drone): the dataset's own 1.5 m
patches drawn on one drone frame and one robot front-camera frame with the capture's homographies (import manifests),
coloured by surface and labelled with the measured Mz. Nothing is hand-placed: corners = patch centre/yaw from
datasets/20261003_gimbal_locD_pair_front/dataset/dataset.json, pixels = world_to_pixel of that frame.
Output: ugv_samples/sim/annotated_{uav,ugv}_view.png
Run: .venv-terrain/bin/python results/20261005_week08_presentation/make_annotated_views.py"""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT = Path('results/20261005_week08_presentation/ugv_samples/sim')
IMP = Path('datasets/20261003_gimbal_locD_drone_p15w2/imports/pgD_run02')
DS = Path('datasets/20261003_gimbal_locD_pair_front')
T_FRONT, T_DRONE = 28.0, 28.0        # chosen frames: robot just before the rock strip
COL = {'coarse_rock': (220, 40, 40), 'fine_gravel': (255, 200, 0), 'smooth': (0, 220, 255), 'boundary': (255, 255, 255)}
NAME = {'coarse_rock': 'rock', 'fine_gravel': 'gravel', 'smooth': 'smooth', 'boundary': 'edge'}
FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
FONT_S = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)

samples = sorted([s for s in json.load(open(DS / 'dataset/dataset.json'))['samples'] if s['run_id'] == 'pgD_run02'],
                 key=lambda s: -s['xy_yaw'][0])
keep = []                            # non-overlapping 1.5 m patches (dataset patches are every ~0.3 m)
for s in samples:
    if not keep or math.dist(s['xy_yaw'][:2], keep[-1]['xy_yaw'][:2]) >= 1.5:
        keep.append(s)
samples = keep
surf = json.load(open(DS / 'surface_labels.json'))['labels']


def frame(manifest, t):
    ims = json.load(open(IMP / manifest))['images']
    return min(ims, key=lambda m: abs(m['t'] - t))


def corners(s, half=0.75):
    x, y, yaw = s['xy_yaw']          # (E, N, yaw) as aligned_patch in ml/aerial_features/pipeline.py
    c, sn = math.cos(yaw), math.sin(yaw)
    pts = []
    for f, l in ((half, half), (half, -half), (-half, -half), (-half, half)):
        pts.append((x + c * f - sn * l, y + sn * f + c * l))
    return pts


def project(H, pts):
    q = np.asarray(H) @ np.c_[np.asarray(pts), np.ones(len(pts))].T
    if np.any(q[2] <= 0):
        return None
    return list(zip(q[0] / q[2], q[1] / q[2]))


def label(d, xy, txt, colour, font, anchor_left=True):
    box = d.textbbox((0, 0), txt, font=font)
    w, h = box[2] - box[0], box[3] - box[1]
    x, y = (xy[0], xy[1] - h / 2) if anchor_left else (xy[0] - w, xy[1] - h / 2)
    d.rectangle([x - 6, y - 4, x + w + 6, y + h + 10], fill=(0, 0, 0))
    d.text((x, y), txt, fill=colour, font=font)


def draw(m, out, font, max_dist=None):
    im = Image.open(m['path']).convert('RGB')
    d = ImageDraw.Draw(im)
    W, Hh = im.size
    cam_e, cam_n = m['camera_center_enu_m'][:2]
    n = 0
    for k, s in enumerate(samples):
        dist = math.dist(s['xy_yaw'][:2], (cam_e, cam_n))
        if max_dist and not (max_dist[0] <= dist <= max_dist[1]):
            continue
        px = project(m['world_to_pixel'], corners(s))
        if px is None or not all(0 <= u < W and 0 <= v < Hh for u, v in px):
            continue
        sf = surf.get(s['patch_id'], {}).get('surface', 'boundary')
        d.polygon(px, outline=COL[sf], width=5)
        vc = sum(p[1] for p in px) / 4
        if max_dist and n % 2:       # UGV view: far patches are close together on screen, so alternate sides
            label(d, (min(p[0] for p in px) - 14, vc), f'{NAME[sf]}  Mz {s["Mz"]:.2f}', COL[sf], font, anchor_left=False)
        else:
            label(d, (max(p[0] for p in px) + 14, vc), f'{NAME[sf]}  Mz {s["Mz"]:.2f}', COL[sf], font)
        n += 1
    print('wrote', out, n, 'patches, frame t =', m['t'])
    return im, d


uav_m = frame('run_manifest.json', T_DRONE)
im, d = draw(uav_m, OUT / 'annotated_uav_view.png', FONT_S)
# robot = front camera position at the drone frame time, projected into the drone image
fm = frame('run_manifest_front.json', uav_m['t'])
q = project(uav_m['world_to_pixel'], [fm['camera_center_enu_m'][:2]])[0]
d.ellipse([q[0] - 34, q[1] - 34, q[0] + 34, q[1] + 34], outline=(255, 255, 255), width=5)
label(d, (q[0] - 46, q[1]), 'UGV', (255, 255, 255), FONT, anchor_left=False)
label(d, (30, 40), 'UAV view, 20 m above (gimbal)', (255, 255, 255), FONT)
im.save(OUT / 'annotated_uav_view.png')

im, d = draw(frame('run_manifest_front.json', T_FRONT), OUT / 'annotated_ugv_view.png', FONT, max_dist=(1.5, 9.0))
label(d, (30, 40), 'UGV front camera', (255, 255, 255), FONT)
im.save(OUT / 'annotated_ugv_view.png')

#!/usr/bin/env python3
"""Pick single session-3 drone frames at surface changes and turn each into a straight-down image for the planner. GPU.

For each chosen surface change (along the s3 R1 track) the mapped drone frame closest to 5 s BEFORE the robot reaches it
is resampled north-up at 1.25 cm/px, +-10 m around the robot (scripts/field/build_odom_mosaic.frame_mappings geometry,
as in training; the robot is NOT blanked). Outputs per frame: frame_<n>.png, frame_<n>_mask.png (inside the camera view),
frame_<n>_actual.json (the robot's real track through the frame, image pixels) and frame_<n>.json (robot position,
start/goal = where the real track enters and leaves the view, odometry -> pixel rule).
Usage: frames_for_planning.py --out DIR --at S_M [S_M ...]   (track distances in metres of s3 R1 points.csv)
"""
import argparse
import csv
import json
import sys
from pathlib import Path

import cv2
import numpy as np
import torch
import torch.nn.functional as Fnn

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_odom_mosaic import frame_mappings  # noqa: E402
from build_outdoor_patch_labels import read_table  # noqa: E402
from dino_whole_frame import REC, DEV  # noqa: E402

RES, HALF = 0.0125, 10.0; NPX = int(2 * HALF / RES)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--at', type=float, nargs='+', required=True)
    a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    R = REC['s3r1']; trk = np.load(R['track']); tel = np.genfromtxt(R['tel'], delimiter=',', names=True); off = json.load(open(R['clock']))['offset_s']
    od = read_table(R['odom']); chk = {int(r['frame']): int(r['flag']) for r in csv.DictReader(open(R['check']))}
    maps = frame_mappings(trk, tel, off, od, chk, 12, 2.0, 2590.0); fr = np.array(sorted(maps)); ft = tel['t_drone_s'][fr] + off
    P = [p for p in csv.DictReader(open(ROOT / 'datasets/20261012_raw_image_dataset/points.csv')) if p['rec'] == 's3r1']
    sm = np.array([float(p['s_m']) for p in P]); tp = np.array([float(p['t']) for p in P])
    tw, th = float(trk['width']), float(trk['height']); sc = 1920 / tw; cap = cv2.VideoCapture(str(R['video']))
    g1 = (torch.arange(NPX, device=DEV) + 0.5) * RES - HALF
    for s_at in a.at:
        t_tr = float(np.interp(s_at, sm, tp)); i = int(np.argmin(np.abs(ft - (t_tr - 5)))); pos = int(fr[i]); M, c0, Rri, _, rp = maps[pos]
        cap.set(cv2.CAP_PROP_POS_FRAMES, pos); ok_, img = cap.read()
        img = cv2.resize(img, (1920, int(round(th * sc))), interpolation=cv2.INTER_AREA)
        ys, xs = rp[1] - g1, rp[0] + g1; gy, gx = torch.meshgrid(ys, xs, indexing='ij')
        Pq = torch.stack([gx - c0[0], gy - c0[1]], -1).double(); rr = Pq @ torch.tensor(M, device=DEV)[:, :2].T + torch.tensor(M, device=DEV)[:, 2]
        q = torch.cat([rr, torch.ones_like(rr[..., :1])], -1) @ torch.tensor(Rri, device=DEV).T; uv = q[..., :2] / q[..., 2:3]
        u, v = uv[..., 0] * sc, uv[..., 1] * sc; W0, H0 = tw * sc, th * sc
        ok = ((u > 0.03 * W0) & (u < 0.97 * W0) & (v > 0.03 * H0) & (v < 0.97 * H0)).cpu().numpy()
        it = torch.from_numpy(img.copy()).to(DEV).permute(2, 0, 1)[None].float()
        g = Fnn.grid_sample(it, torch.stack([u / (W0 - 1) * 2 - 1, v / (H0 - 1) * 2 - 1], -1).float()[None], mode='bilinear', align_corners=True)
        im = g[0].permute(1, 2, 0).clamp(0, 255).byte().cpu().numpy(); im[~ok] = 0
        to_px = lambda x, y: [float((x - rp[0] + HALF) / RES), float((rp[1] + HALF - y) / RES)]
        tt = float(ft[i]); m = (od['t'] > tt - 30) & (od['t'] < tt + 30)
        path = [to_px(x, y) for x, y in zip(od['x'][m], od['y'][m])]
        inside = [p for p in path if 40 < p[0] < NPX - 40 and 40 < p[1] < NPX - 40 and ok[int(p[1]), int(p[0])]]
        # keep the continuous stretch through the robot's position at frame time
        name = f'frame_{pos:06d}'; cv2.imwrite(str(out / f'{name}.png'), im); cv2.imwrite(str(out / f'{name}_mask.png'), ok.astype(np.uint8) * 255)
        json.dump(inside[::5], open(out / f'{name}_actual.json', 'w'))
        meta = dict(frame=pos, t=tt, robot_xy=[float(rp[0]), float(rp[1])], m_per_px=RES, surface_change_at_s_m=s_at,
                    start_px=inside[0] if inside else None, goal_px=inside[-1] if inside else None, valid_share=float(ok.mean()))
        json.dump(meta, open(out / f'{name}.json', 'w'), indent=1); print(name, json.dumps(meta), flush=True)


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Stitch a short clip (e.g. 10–20 s) of a session-3 drone video into ONE straight-down image for the planner. GPU.

Frames of s3 R1 between --t0 and --t0 + --seconds with a verified mapping (build_odom_mosaic.frame_mappings, ~8 per s)
are resampled north-up at 1.25 cm/px on a grid of +-HALF m around the robot's middle position; each cell takes its colour
from the frame where it lies closest to the robot (best aligned), only within --max-dist m of the robot and never within
0.8 m of it (the robot does not appear). Outputs clip.png, clip_mask.png, clip_actual.json (robot's real track, pixels),
clip.json (centre, start/goal = where the real track enters and leaves the stitched area).
Usage: stitch_clip.py --t0 T --seconds 15 --out DIR [--half 15] [--max-dist 6]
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

RES = 0.0125


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--t0', type=float, required=True); ap.add_argument('--seconds', type=float, default=15)
    ap.add_argument('--out', required=True); ap.add_argument('--half', type=float, default=15.0); ap.add_argument('--max-dist', type=float, default=6.0)
    a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True); NPX = int(2 * a.half / RES)
    R = REC['s3r1']; trk = np.load(R['track']); tel = np.genfromtxt(R['tel'], delimiter=',', names=True); off = json.load(open(R['clock']))['offset_s']
    od = read_table(R['odom']); chk = {int(r['frame']): int(r['flag']) for r in csv.DictReader(open(R['check']))}
    maps = frame_mappings(trk, tel, off, od, chk, 6, 2.0, 2590.0)
    use = [f for f in sorted(maps) if a.t0 <= tel['t_drone_s'][f] + off <= a.t0 + a.seconds]
    if len(use) < 5:
        raise SystemExit(f'only {len(use)} mapped frames in this clip')
    tm = a.t0 + a.seconds / 2; c = np.array([np.interp(tm, od['t'], od['x']), np.interp(tm, od['t'], od['y'])])
    g1 = (torch.arange(NPX, device=DEV) + 0.5) * RES - a.half; gy, gx = torch.meshgrid(c[1] - g1, c[0] + g1, indexing='ij')
    rgb = torch.zeros((3, NPX, NPX), device=DEV); best = torch.full((NPX, NPX), float('inf'), device=DEV)
    tw, th = float(trk['width']), float(trk['height']); sc = 1920 / tw; W0, H0 = tw * sc, th * sc
    cap = cv2.VideoCapture(str(R['video'])); cap.set(cv2.CAP_PROP_POS_FRAMES, use[0]); pos = use[0]; ws = set(use)
    while pos <= use[-1]:
        if not cap.grab():
            break
        if pos in ws:
            _, img = cap.retrieve(); img = cv2.resize(img, (1920, int(round(H0))), interpolation=cv2.INTER_AREA)
            M, c0, Rri, _, rp = maps[pos]
            Pq = torch.stack([gx - c0[0], gy - c0[1]], -1).double(); rr = Pq @ torch.tensor(M, device=DEV)[:, :2].T + torch.tensor(M, device=DEV)[:, 2]
            q = torch.cat([rr, torch.ones_like(rr[..., :1])], -1) @ torch.tensor(Rri, device=DEV).T; uv = q[..., :2] / q[..., 2:3]
            u, v = uv[..., 0] * sc, uv[..., 1] * sc
            dr = torch.hypot(gx - rp[0], gy - rp[1]).float()
            ok = (u > 0.03 * W0) & (u < 0.97 * W0) & (v > 0.03 * H0) & (v < 0.97 * H0) & (dr > 0.8) & (dr < a.max_dist)
            take = ok & (dr < best)
            if take.any():
                it = torch.from_numpy(img.copy()).to(DEV).permute(2, 0, 1)[None].float()
                col = Fnn.grid_sample(it, torch.stack([u / (W0 - 1) * 2 - 1, v / (H0 - 1) * 2 - 1], -1).float()[None], mode='bilinear', align_corners=True)[0]
                rgb[:, take] = col[:, take]; best[take] = dr[take]
        pos += 1
    valid = torch.isfinite(best).cpu().numpy(); im = rgb.permute(1, 2, 0).clamp(0, 255).byte().cpu().numpy()
    to_px = lambda x, y: [float((x - c[0] + a.half) / RES), float((c[1] + a.half - y) / RES)]
    m = (od['t'] >= a.t0 - 10) & (od['t'] <= a.t0 + a.seconds + 10)
    path = [to_px(x, y) for x, y in zip(od['x'][m], od['y'][m])]
    inside = [p for p in path if 40 < p[0] < NPX - 40 and 40 < p[1] < NPX - 40 and valid[int(p[1]), int(p[0])]]
    cv2.imwrite(str(out / 'clip.png'), im); cv2.imwrite(str(out / 'clip_mask.png'), valid.astype(np.uint8) * 255)
    json.dump(inside[::5], open(out / 'clip_actual.json', 'w'))
    meta = dict(recording='s3r1', t0=a.t0, seconds=a.seconds, frames=len(use), centre_xy=c.tolist(), m_per_px=RES, half_m=a.half,
                valid_share=float(valid.mean()), start_px=inside[0] if inside else None, goal_px=inside[-1] if inside else None)
    json.dump(meta, open(out / 'clip.json', 'w'), indent=1); print(json.dumps(meta))


if __name__ == '__main__':
    main()

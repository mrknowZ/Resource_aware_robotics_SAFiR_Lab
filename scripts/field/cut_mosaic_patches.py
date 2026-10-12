#!/usr/bin/env python3
"""Drone "prior map" patches for every session from the s3 drone mosaics. REAL data.

The s3 drone flight (7 Oct) is used as a map for drives on 26 Sep (s1), 4 Oct (s2) and 7 Oct (s3), all on the same
campus ground. All sessions are cut from the SAME mosaics (results/20261010_s3_deployment/mosaic_r{1,2}.npz, 2.5 cm/px,
painted only within 4 m of the s3 robot track; build_odom_mosaic.py), so the image source is identical and only the
drive day differs.
Poses:
  - s3 R1 / R2: label-patch odometry pose (that recording's mosaic frame);
  - s1 / s2: LiDAR-registered pose (results/20261011_session_registration/registered_patches_<s>.csv, accuracy ≈ ±1 m);
    windows with an inconsistency > 5 m to their neighbour are excluded.
Patch: 1.5 m square at the pose, top = robot forward, left = robot left (as cut_drone_patches.py), 128 px. Rejected if
< 95 % of its pixels are painted in the mosaic.
Writes <out>/patches/<patch_id>.png and <out>/mosaic_patches.json {patch_id: {image, source, pose, registration, valid}}.
Usage: cut_mosaic_patches.py --out DIR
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
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
MOS = {'s3r1': ROOT / 'results/20261010_s3_deployment/mosaic_r1.npz', 's3r2': ROOT / 'results/20261010_s3_deployment/mosaic_r2.npz'}
LAB = {'s3r1': ROOT / 'results/20261008_jackal_s3_drone_patches/labels_smooth05/s3r1_patch_1p5m.csv',
       's3r2': ROOT / 'results/20261008_jackal_s3_drone_patches/labels_smooth05/s3r2_patch_1p5m.csv'}
REG = ROOT / 'results/20261011_session_registration'


def poses():
    P = []
    for rec, f in LAB.items():
        for r in csv.DictReader(open(f)):
            P.append(dict(patch_id=f"{r['session']}_{r['run']}_{int(r['unit']):05d}", target=rec, x=float(r['x']), y=float(r['y']),
                          yaw=float(r['yaw']), registration='own odometry'))
    reg = json.load(open(REG / 'registration.json'))
    for ses in ('s1', 's2'):
        bad = set()
        res = reg[ses]
        for k, w in enumerate(res):
            if w.get('consistency_with_previous_m', 0) > 5:      # one of the pair is wrong: drop both
                bad |= {k, k - 1}
        from register_sessions_lidar import windows
        WIN = windows(ses); badp = {f"{q['session']}_{q['run']}_{int(q['unit']):05d}" for k in bad for q in WIN[k]['rows']}
        for r in csv.DictReader(open(REG / f'registered_patches_{ses}.csv')):
            if r['status'] != 'ACCEPT' or r['patch_id'] in badp:
                continue
            P.append(dict(patch_id=r['patch_id'], target=r['target'], x=float(r['x']), y=float(r['y']), yaw=float(r['yaw']),
                          registration=f"lidar (share {r['inlier_share']}, rms {r['inlier_rms_m']} m), approx +-1 m"))
    return P


def main():
    import sys
    import torch
    import torch.nn.functional as Fn
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--out', required=True, type=Path); ap.add_argument('--pixels', type=int, default=128); ap.add_argument('--patch-m', type=float, default=1.5)
    ap.add_argument('--batch', type=int, default=256)
    add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs([a.out], overwrite=a.overwrite); (a.out / 'patches').mkdir(parents=True, exist_ok=True)
    dev = 'cuda' if torch.cuda.is_available() else 'cpu'; print('device', dev)
    if dev != 'cuda':
        print('WARNING: no GPU, running on CPU')
    n = a.pixels; h = a.patch_m / 2; u = (np.arange(n) + 0.5) / n * a.patch_m - h
    FW, LF = np.meshgrid(u[::-1], u[::-1], indexing='ij'); FW = torch.tensor(FW.copy(), device=dev, dtype=torch.float32); LF = torch.tensor(LF.copy(), device=dev, dtype=torch.float32)
    P = poses(); out = {}; cnt = {}
    for rec, path in MOS.items():
        m = np.load(path); x0, y0, res = float(m['x0']), float(m['y0']), float(m['res']); H, W = m['valid'].shape
        img = torch.tensor(m['rgb'], device=dev).permute(2, 0, 1)[None].half()                # 1 x 3 x H x W (BGR)
        val = torch.tensor(m['valid'], device=dev)[None, None].half()
        Q = [p for p in P if p['target'] == rec]
        for b in range(0, len(Q), a.batch):
            B = Q[b:b + a.batch]; pr = torch.tensor([[p['x'], p['y'], p['yaw']] for p in B], device=dev, dtype=torch.float32)
            c, sn = torch.cos(pr[:, 2])[:, None, None], torch.sin(pr[:, 2])[:, None, None]
            X = pr[:, 0, None, None] + c * FW - sn * LF; Y = pr[:, 1, None, None] + sn * FW + c * LF
            gx = ((X - x0) / res + 0.5) / W * 2 - 1; gy = ((Y - y0) / res + 0.5) / H * 2 - 1     # align_corners=False
            grid = torch.stack([gx, gy], -1).half()
            patches = Fn.grid_sample(img.expand(len(B), -1, -1, -1), grid, mode='bilinear', align_corners=False)
            vv = Fn.grid_sample(val.expand(len(B), -1, -1, -1), grid, mode='nearest', align_corners=False).float().mean((1, 2, 3))
            patches = patches.clamp(0, 255).byte().permute(0, 2, 3, 1).cpu().numpy(); vv = vv.cpu().numpy()
            for p, im_, v in zip(B, patches, vv):
                key = p['patch_id'].split('_')[0] if not p['patch_id'].startswith('s3') else rec
                cnt.setdefault(key, [0, 0]); cnt[key][1] += 1
                if v < 0.95:
                    continue
                f = f"patches/{p['patch_id']}.png"; cv2.imwrite(str(a.out / f), im_); cnt[key][0] += 1
                out[p['patch_id']] = dict(image=f, source=f'mosaic_{rec}', pose=[p['x'], p['y'], p['yaw']], registration=p['registration'],
                                          valid=round(float(v), 3), imaged='2026-10-07 (s3 drone flight)')
        del img, val; torch.cuda.empty_cache()
    json.dump(dict(note='prior-map patches cut from the s3 drone mosaics (GPU grid_sample); s1/s2 poses LiDAR-registered (approx +-1 m)', patches=out),
              open(a.out / 'mosaic_patches.json', 'w'), indent=1)
    print({k: f'{v[0]}/{v[1]}' for k, v in cnt.items()})


if __name__ == '__main__':
    main()

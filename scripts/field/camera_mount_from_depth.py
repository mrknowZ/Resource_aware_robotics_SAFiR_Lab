#!/usr/bin/env python3
"""Front-camera (D435) mount from its own depth stream: height above the ground and tilt, per session. REAL data.

Per depth frame (uint16 mm, depth optical frame): back-project the lower image (rows > 260, depth 0.4–5 m, every 4th
pixel), RANSAC plane (2 cm), refit on inliers by SVD. Up normal n (camera y points down):
  height = distance from the camera to the plane; tilt_down = asin(−n_z) (negative = tilted UP);
  roll = atan2(n_x, −n_y). NOTE: the camera model's mount_roll_deg has the OPPOSITE sign (checked numerically with
  front_camera_model.camera_pose: mount roll +2° → this formula −2°), so the config stores −roll.
Medians over frames with ≥ 70 % inliers. Per surface where the time maps to a session-3 v4 patch terrain (±2 s), or the
session surface for s1 (asphalt) / s2 (grass). The colour camera differs from the depth frame by the factory
extrinsics (≈ 15 mm sideways, < 1° rotation), which are applied to the reported pitch and roll.
Grass gives the canopy, not the soil (LiDAR shows ≈ 8 cm), so the mount is taken from hard ground.
Writes results/20261011_camera_from_depth/{mount_from_depth.json, README.md} and
config/field/camera/j100_0751_d435_mount_DEPTH_20261011.json (status "derived_from_depth", not "measured").
"""

if __package__:
    from .output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
else:
    try:
        from output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
    except ModuleNotFoundError:  # importlib file-based loading from repository tests
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
import json
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_outdoor_patch_labels import read_table  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]; F = ROOT / 'datasets/field'; OUT = ROOT / 'results/20261011_camera_from_depth'
SES = {'s1': (F / '20260926_jackal_outdoor_s1/clean_v1/media', F / '20260926_jackal_outdoor_s1/clean_v1/tables', 'asphalt'),
       's2': (F / '20261004_jackal_outdoor_s2/depth', F / '20261004_jackal_outdoor_s2/20261004T215917Z_j100_0751_s2_grass_gravel_clean_v1/tables', 'grass'),
       's3r1': (F / '20261007_jackal_outdoor_s3/depth_r1', F / '20261007_jackal_outdoor_s3/20261007T212358Z_j100_0751_s3_clean_v1/tables', None),
       's3r2': (F / '20261007_jackal_outdoor_s3/depth_r2', F / '20261007_jackal_outdoor_s3/20261007T220054Z_j100_0751_s3_clean_v1/tables', None)}
HARD = {'asphalt', 'concrete', 'gravel_packed'}


def plane(d, K, rng):
    fx, fy, cx, cy = K; vv, uu = np.mgrid[0:d.shape[0]:4, 0:d.shape[1]:4]; z = d[::4, ::4].astype(float) / 1000
    m = (z > 0.4) & (z < 5) & (vv > 260)
    if m.sum() < 500:
        return None
    Z = z[m]; P = np.c_[(uu[m] - cx) * Z / fx, (vv[m] - cy) * Z / fy, Z]; best = None
    for _ in range(150):
        s = P[rng.choice(len(P), 3, replace=False)]; n = np.cross(s[1] - s[0], s[2] - s[0]); nn = np.linalg.norm(n)
        if nn < 1e-9:
            continue
        n /= nn; inl = np.abs(P @ n - n @ s[0]) < 0.02
        if best is None or inl.sum() > best.sum():
            best = inl
    Q = P[best]; c = Q.mean(0); n = np.linalg.svd(Q - c)[2][2]
    if n[1] > 0:
        n = -n
    return n, float(-(n @ c)), float(best.mean())


def main():
    overwrite = consume_overwrite_flag()
    guard_outputs([OUT, ROOT / 'config/field/camera/j100_0751_d435_mount_DEPTH_20261011.json'], overwrite=overwrite)
    OUT.mkdir(parents=True, exist_ok=True); rng = np.random.default_rng(0)
    v4 = json.load(open(ROOT / 'datasets/20261010_jackal_s3_drone_v4/dataset.json'))['samples']
    tt = np.array([s['t'] for s in v4]); terr = np.array([s['terrain'] for s in v4]); res = {}; hard_all = []
    for ses, (med, tab, surf) in SES.items():
        info = read_table(tab / 'sensors__camera_0__depth__camera_info.csv.gz'); K = (info['k.0'][0], info['k.4'][0], info['k.2'][0], info['k.5'][0])
        ex = read_table(tab / 'sensors__camera_0__extrinsics__depth_to_color.csv.gz') if (tab / 'sensors__camera_0__extrinsics__depth_to_color.csv.gz').exists() else None
        Rdc = np.array([ex[f'rotation.{i}'][0] for i in range(9)]).reshape(3, 3) if ex else np.eye(3)
        rows = []
        for f in sorted((med / 'depth_png16').glob('*.png')):
            t = float(f.stem); p = plane(cv2.imread(str(f), -1), K, rng)
            if p is None or p[2] < 0.7:
                continue
            n = Rdc @ p[0]                      # normal in the colour optical frame (rotation only; extrinsics map depth -> colour)
            if surf:
                s = surf
            else:
                j = int(np.argmin(np.abs(tt - t))); s = terr[j] if abs(tt[j] - t) < 2 else 'unknown'
            rows.append((s, p[1], float(np.degrees(np.arcsin(-n[2]))), float(np.degrees(np.arctan2(n[0], -n[1])))))
        q = lambda a: [round(float(x), 3) for x in np.percentile(a, [25, 50, 75])]
        by = {}
        for s in sorted({r[0] for r in rows}):
            v = np.array([r[1:] for r in rows if r[0] == s])
            if len(v) >= 10:
                by[s] = dict(n=len(v), height_m=q(v[:, 0]), tilt_down_deg=q(v[:, 1]), roll_deg=q(v[:, 2]))
        hard = np.array([r[1:] for r in rows if r[0] in HARD]); hard_all += [r[1:] for r in rows if r[0] in HARD]
        res[ses] = dict(frames=len(rows), by_surface=by,
                        hard_ground=dict(n=len(hard), height_m=q(hard[:, 0]), tilt_down_deg=q(hard[:, 1]), roll_deg=q(hard[:, 2])) if len(hard) >= 10 else None)
        print(ses, json.dumps(res[ses]['hard_ground']), {k: v['height_m'][1] for k, v in by.items()})
    H = np.array(hard_all)
    cal = {'schema': 'jackal_d435_mount/v1', 'robot': 'j100_0751', 'camera': 'camera_0 colour (Intel RealSense D435)', 'status': 'derived_from_depth',
           'values': {'height_m': round(float(np.median(H[:, 0])), 3), 'forward_offset_m': 0.20, 'lateral_offset_m': 0.0,
                      'mount_pitch_deg': round(float(np.median(H[:, 1])), 2), 'mount_roll_deg': round(-float(np.median(H[:, 2])), 2), 'mount_yaw_deg': 0.0},
           'uncertainty': {'height_m': round(float(np.subtract(*np.percentile(H[:, 0], [75, 25])) / 1.35), 3),
                           'mount_pitch_deg': round(float(np.subtract(*np.percentile(H[:, 1], [75, 25])) / 1.35), 2)},
           'provenance': {'method': 'ground plane in the D435 depth stream on hard ground, scripts/field/camera_mount_from_depth.py',
                          'frames': int(len(H)), 'sessions': list(SES),
                          'notes': 'NOT a tape measurement. pitch sign: positive = down. forward/lateral/yaw assumed (not observable from a plane).'}}
    json.dump(cal, open(ROOT / 'config/field/camera/j100_0751_d435_mount_DEPTH_20261011.json', 'w'), indent=1)
    json.dump(res, open(OUT / 'mount_from_depth.json', 'w'), indent=1); print(json.dumps(cal['values']), cal['uncertainty'])


if __name__ == '__main__':
    main()

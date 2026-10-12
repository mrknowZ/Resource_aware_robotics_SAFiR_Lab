#!/usr/bin/env python3
"""D435 colour-camera mount model for the Jackal (shared by the BEV patch cutter and the calibration check).

Conventions (robot base frame, REP-103): x forward, y left, z up; origin = robot centre (midpoint between the wheel
axles) projected onto the ground. Mount angles, applied as Rz(yaw)·Ry(pitch)·Rx(roll):
  mount_pitch_deg  > 0 = optical axis tilted DOWN;   mount_roll_deg  > 0 = right side down (rotation about x);
  mount_yaw_deg    > 0 = optical axis turned to the LEFT.
Lens position: forward_offset_m (x), lateral_offset_m (y, + = left), height_m (z, above the ground the robot stands on).
Optical frame: x right, y down, z forward. Robot attitude per frame comes from imu_0/data roll/pitch and odometry yaw.

Calibration file (JSON), schema 'jackal_d435_mount/v1':
{
  "schema": "jackal_d435_mount/v1", "robot": "j100_0751", "camera": "camera_0 colour (D435)",
  "status": "measured" | "estimated" | "template",
  "values": {"height_m": .., "forward_offset_m": .., "lateral_offset_m": .., "mount_pitch_deg": .., "mount_roll_deg": .., "mount_yaw_deg": ..},
  "uncertainty": {same keys: 1-sigma or measurement resolution},
  "provenance": {"date": .., "measured_by": .., "method": .., "notes": ..}
}
A legacy flat file ({height_m, mount_pitch_deg, mount_roll_deg, forward_offset_m}) is still accepted: missing lateral
offset and yaw are 0 and the forward offset defaults to 0.20 m, exactly as the pipeline assumed before 2026-10-11.
"""
import json

import numpy as np

KEYS = ('height_m', 'forward_offset_m', 'lateral_offset_m', 'mount_pitch_deg', 'mount_roll_deg', 'mount_yaw_deg')
OPT2LINK = np.array([[0, 0, 1], [-1, 0, 0], [0, -1, 0]], float)   # optical -> camera link


def rot(roll, pitch, yaw):
    cr, sr, cp, sp, cy, sy = np.cos(roll), np.sin(roll), np.cos(pitch), np.sin(pitch), np.cos(yaw), np.sin(yaw)
    Rx = np.array([[1, 0, 0], [0, cr, -sr], [0, sr, cr]]); Ry = np.array([[cp, 0, sp], [0, 1, 0], [-sp, 0, cp]])
    Rz = np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]])
    return Rz @ Ry @ Rx


def load_calib(path):
    """Returns (values dict with all six KEYS, status, raw dict). Refuses a template with missing values."""
    with open(path) as stream:
        raw = json.load(stream)
    if 'schema' in raw and raw['schema'] != 'jackal_d435_mount/v1':
        raise SystemExit(f'{path}: unsupported calibration schema {raw["schema"]!r}')
    if raw.get('schema') == 'jackal_d435_mount/v1':
        v = dict(raw['values']); status = raw.get('status', 'unknown')
    else:                                                   # legacy flat file (pre 2026-10-11)
        v = {k: raw[k] for k in ('height_m', 'mount_pitch_deg', 'mount_roll_deg') if k in raw}
        v['forward_offset_m'] = raw.get('forward_offset_m', 0.20); status = 'estimated (legacy file)'
        v['lateral_offset_m'] = 0.0; v['mount_yaw_deg'] = 0.0
    missing = [k for k in KEYS if v.get(k) is None]
    if missing:
        raise SystemExit(f'{path}: calibration values missing {missing} (status {status}); fill them in before use')
    values = {}
    for k in KEYS:
        try:
            value = float(v[k])
        except (TypeError, ValueError):
            raise SystemExit(f'{path}: {k} must be a finite numeric value') from None
        if isinstance(v[k], bool) or not np.isfinite(value):
            raise SystemExit(f'{path}: {k} must be a finite numeric value')
        values[k] = value
    if values['height_m'] <= 0:
        raise SystemExit(f'{path}: height_m must be positive')
    return values, status, raw


def camera_pose(cal, x, y, yaw, roll, pitch):
    """Optical->world rotation Rc and lens centre C for robot pose (x, y, yaw) and attitude (roll, pitch), radians."""
    Rr = rot(roll, pitch, yaw)
    Rc = Rr @ rot(np.radians(cal['mount_roll_deg']), np.radians(cal['mount_pitch_deg']), np.radians(cal['mount_yaw_deg'])) @ OPT2LINK
    C = np.array([x, y, 0.0]) + Rr @ np.array([cal['forward_offset_m'], cal['lateral_offset_m'], cal['height_m']])
    return Rc, C


def project(K, Rc, C, G):
    """World points G (N, 3) -> pixels (N, 2) and depth along the optical axis (N,)."""
    Xc = (G - C) @ Rc
    return Xc[:, :2] / Xc[:, 2:3] * [K[0, 0], K[1, 1]] + [K[0, 2], K[1, 2]], Xc[:, 2]

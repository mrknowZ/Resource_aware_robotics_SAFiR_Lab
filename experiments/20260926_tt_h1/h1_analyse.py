#!/usr/bin/env python3
"""Offline: H1 drive-over analysis for h1_probe.py drive folders. Unique IMU updates only (duplicated RPC reads
dropped); position along the lane by interpolating pose N at IMU time. Prints per-0.5 m acc-z std, roll-rate std,
and the roll/pitch excursion inside [lo, hi] vs outside. Usage: h1_analyse.py DIR lo hi [N0 N1]"""
import json, sys
import numpy as np
d, lo, hi = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
n0 = float(sys.argv[4]) if len(sys.argv) > 4 else lo - 3.0
n1 = float(sys.argv[5]) if len(sys.argv) > 5 else hi + 3.0
imu = np.loadtxt(f'{d}/imu.txt'); pose = np.loadtxt(f'{d}/pose.txt')
keep = np.r_[True, np.any(np.diff(imu[:, 1:], axis=0) != 0, axis=1) & (np.diff(imu[:, 0]) > 0)]
u = imu[keep]; t = u[:, 0]
N = np.interp(t, pose[:, 0], pose[:, 1])
rate = len(u) / (t[-1] - t[0])
inr = (N >= lo) & (N < hi); out = ((N >= n0) & (N < lo)) | ((N >= hi) & (N < n1))
pin = (pose[:, 1] >= lo) & (pose[:, 1] < hi); pout = ((pose[:, 1] >= n0) & (pose[:, 1] < lo)) | ((pose[:, 1] >= hi) & (pose[:, 1] < n1))
def rng(x):
    return float(np.ptp(np.degrees(x))) if len(x) else float('nan')
res = {'dir': d, 'object_zone_N': [lo, hi], 'control_zone_N': [n0, n1], 'unique_imu_per_s': rate,
       'az_std_object': float(u[inr, 3].std()), 'az_std_control': float(u[out, 3].std()),
       'gx_std_object': float(u[inr, 4].std()), 'gx_std_control': float(u[out, 4].std()),
       'roll_range_deg_object': rng(pose[pin, 8]), 'roll_range_deg_control_max_1m': None,
       'pitch_range_deg_object': rng(pose[pin, 9])}
# control roll/pitch range per 1.2 m window (same length as the object zone) for a fair comparison
wins = []
for a in np.arange(n0, n1 - (hi - lo), 0.3):
    if a + (hi - lo) <= lo or a >= hi:
        m = (pose[:, 1] >= a) & (pose[:, 1] < a + (hi - lo))
        if m.sum() > 3:
            wins.append((rng(pose[m, 8]), rng(pose[m, 9])))
res['roll_range_deg_control_max_1m'] = max(w[0] for w in wins) if wins else None
res['pitch_range_deg_control_max'] = max(w[1] for w in wins) if wins else None
res['az_std_ratio'] = res['az_std_object'] / res['az_std_control']
res['gx_std_ratio'] = res['gx_std_object'] / res['gx_std_control']
print(json.dumps(res, indent=1))

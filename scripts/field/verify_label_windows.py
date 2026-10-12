#!/usr/bin/env python3
"""Check EVERY label reading (build_trajectory_labels.py patch CSV) against the raw robot signals in its window.
REAL data, offline, numpy only. Nothing is changed; each label gets measured facts and flags.

Per label window [t_start, t_end] (robot clock):
  imu_n, imu_rate_hz, imu_max_gap_s     sensors/imu_0/data_raw (50 Hz expected)
  odom_max_gap_s                         platform/odom
  power_n                                MCU power samples (1 Hz; ≥ 1 expected for energy)
  v_min, v_max, v_cv                     wheel-odometry speed inside the window (cv = sd/mean)
  acc_max                                max |dv/dt| (0.5 s smoothing), m/s²
  yawrate_max_dps                        max |wz|, deg/s
  cmd_min, cmd_max                       joystick linear.x (zero-order hold) inside the window
  az_sat                                 fraction of |a_z − g| > 15 m/s² (impact/saturation)
  mz_spike                               |log Mz − median log Mz of ±5 neighbours in the same run| (Mz outlier score)
Flags (1 = suspicious): imu (rate < 45 Hz or gap > 0.1 s), odom_gap (> 0.1 s), stop (v_min < 0.15), speed (v_cv >
0.25), accel (> 1.0 m/s²), turn (> 30 °/s), cmd (joystick reversed or zero inside the window), spike (> log 2).

Usage: verify_label_windows.py --tables DIR --labels CSV --out CSV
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
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_outdoor_patch_labels import find_table, read_table  # noqa: E402


def smooth(y, k):
    k = max(1, int(k)); return np.convolve(y, np.ones(k) / k, mode='same')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--tables', required=True); ap.add_argument('--labels', required=True); ap.add_argument('--out', required=True)
    add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs([a.out], overwrite=a.overwrite)
    im = read_table(find_table(a.tables, 'sensors__imu_0__data_raw'))
    od = read_table(find_table(a.tables, 'platform__odom'))
    pw = read_table(find_table(a.tables, 'platform__mcu__status__power'))
    cm = read_table(find_table(a.tables, 'joy_teleop__cmd_vel'))
    ct = cm['t'] if 't' in cm else cm['t_bag']
    ot = od['t']; ov = np.abs(od['vx']); fs_o = 1 / np.median(np.diff(ot))
    acc = np.abs(np.gradient(smooth(ov, 0.5 * fs_o), ot))
    L = list(csv.DictReader(open(a.labels)))
    mz = np.array([float(r['Mz']) for r in L]); runs = np.array([r['run'] for r in L])
    rows = []
    for k, r in enumerate(L):
        ta, tb = float(r['t_start']), float(r['t_end'])
        mi = (im['t'] >= ta) & (im['t'] <= tb); ti = im['t'][mi]
        mo = (ot >= ta) & (ot <= tb); to = ot[mo]
        mp = (pw['t'] >= ta - 0.5) & (pw['t'] <= tb + 0.5)
        mc = (ct >= ta) & (ct <= tb)
        cvals = cm['linear.x'][mc] if mc.any() else np.array([np.interp(ta, ct, cm['linear.x'])])
        same = np.flatnonzero(runs == runs[k]); pos = np.searchsorted(same, k)
        nb = same[max(0, pos - 5):pos + 6]; nb = nb[nb != k]
        v = ov[mo]
        row = dict(patch_id=f"{r['session']}_{r['run']}_{int(r['unit']):05d}", t_start=ta, t_end=tb,
                   imu_n=int(mi.sum()), imu_rate_hz=round(mi.sum() / max(tb - ta, 1e-9), 1),
                   imu_max_gap_s=round(float(np.diff(np.r_[ta, ti, tb]).max()), 3) if len(ti) else 99.0,
                   odom_max_gap_s=round(float(np.diff(np.r_[ta, to, tb]).max()), 3) if len(to) else 99.0,
                   power_n=int(mp.sum()),
                   v_min=round(float(v.min()), 3) if len(v) else np.nan, v_max=round(float(v.max()), 3) if len(v) else np.nan,
                   v_cv=round(float(v.std() / max(v.mean(), 1e-6)), 3) if len(v) else np.nan,
                   acc_max=round(float(acc[mo].max()), 3) if mo.any() else np.nan,
                   yawrate_max_dps=round(float(np.degrees(np.abs(od['wz'][mo]).max())), 1) if mo.any() else np.nan,
                   cmd_min=round(float(cvals.min()), 3), cmd_max=round(float(cvals.max()), 3),
                   az_sat=round(float((np.abs(im['az'][mi] - 9.81) > 15).mean()), 4) if mi.any() else np.nan,
                   mz_spike=round(float(abs(np.log(mz[k]) - np.median(np.log(mz[nb])))), 3) if len(nb) else 0.0)
        row.update(flag_imu=int(row['imu_rate_hz'] < 45 or row['imu_max_gap_s'] > 0.1),
                   flag_odom_gap=int(row['odom_max_gap_s'] > 0.1), flag_stop=int(row['v_min'] < 0.15),
                   flag_speed=int(row['v_cv'] > 0.25), flag_accel=int(row['acc_max'] > 1.0),
                   flag_turn=int(row['yawrate_max_dps'] > 30), flag_cmd=int(row['cmd_min'] <= 0.0),
                   flag_spike=int(row['mz_spike'] > np.log(2)), flag_power=int(row['power_n'] < 1))
        rows.append(row)
    with open(a.out, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    fl = [k for k in rows[0] if k.startswith('flag_')]
    print(f'{len(rows)} labels;', ', '.join(f"{k[5:]} {sum(r[k] for r in rows)}" for k in fl),
          f"; any flag {sum(any(r[k] for k in fl) for r in rows)}")


if __name__ == '__main__':
    main()

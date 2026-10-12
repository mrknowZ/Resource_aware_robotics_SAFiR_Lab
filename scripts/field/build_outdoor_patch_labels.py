#!/usr/bin/env python3
"""Per-patch terrain labels (Fortin et al. style) from a REAL Jackal outdoor recording (clean_v1 tables).

Real robot data, offline. For each straight pass, 1.5 m patches are laid along the wheel-odometry path (patch
centres every --spacing m; each patch = the time the robot takes to cover [s_c - L/2, s_c + L/2]) and labelled with
the SAME label functions as the simulation reproduction (`ml/terrain_costs/labels.py`):
  * Mz      = ln(1 + band power of IMU data_raw a_z), band --band (default 1-20 Hz: the IMU is 50 Hz, Nyquist 25 Hz,
              so the paper's 1-30 Hz band is impossible -- declared deviation); Mz_1_15 also given (the simulation's band)
  * Momega  = mean of sqrt(gx^2 + gy^2) (roll/pitch-rate norm) over the patch
  * Mp_motor_J = integral of V_batt(t) x (I_left + I_right)(t) dt over the patch: V_batt from the 1 Hz MCU power topic
              (linearly interpolated), per-side driver currents from the 50 Hz motor feedback. Motor (drive) energy.
  * Mp_mcu_total_J / Mp_mcu_drive_J = the same integral with the 1 Hz MCU total / drive current (interpolated) — the
              total-battery version is closest to the paper's definition (main-battery I x V) but only 1 Hz.
Unsmoothed per patch (no Gaussian along the path); patches overlap when spacing < L (neighbours are correlated).
Each patch is matched to D435 colour frames in which its centre is --view-min..--view-max m AHEAD of the robot along
the driven path (the camera has no TF: base_link is used as the camera position).

Usage:
  build_outdoor_patch_labels.py --tables <clean_v1/tables> --passes <summary.json | passes.csv> --out <dir>
                                [--frames <media/d435_color_frames.csv.gz>] [--config topics.json]
passes.csv columns (next sessions): pass, t_start, t_end[, surface, direction].  --config maps the table names
(default: session-1 / OUTDOOR_PLAN.md topic names, namespace stripped, '/' -> '__').
Outputs: patches.csv, passes_used.csv, label_summary.json, README stub numbers.  numpy only (+ repo label code).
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
import os
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
from ml.terrain_costs.labels import compute_momega, compute_mz  # noqa: E402

DEFAULT_TABLES = {   # table file stem (topic without namespace, '/' -> '__')  — topic names as in OUTDOOR_PLAN.md
    'odom': 'platform__odom', 'imu': 'sensors__imu_0__data_raw', 'feedback': 'platform__motors__feedback',
    'power': 'platform__mcu__status__power',
}
DEFAULT_COLUMNS = {
    'odom': {'t': 't', 'x': 'x', 'y': 'y', 'yaw': 'yaw', 'v': 'vx'},
    'imu': {'t': 't', 'az': 'az', 'gx': 'gx', 'gy': 'gy'},
    'feedback': {'t': 't', 'i_left': 'drivers.0.current', 'i_right': 'drivers.1.current'},
    'power': {'t': 't', 'v_batt': 'measured_voltages.0', 'i_total': 'measured_currents.0', 'i_drive': 'measured_currents.2'},
}


def read_table(path):
    """CSV or CSV.GZ -> {column: float array} (non-numeric columns dropped)."""
    opener = gzip.open if str(path).endswith('.gz') else open
    with opener(path, 'rt') as f:
        rows = list(csv.reader(f))
    hdr, body = rows[0], rows[1:]
    out = {}
    for k, c in enumerate(hdr):
        try:
            out[c] = np.array([float(r[k]) if k < len(r) and r[k] != '' else np.nan for r in body])
        except ValueError:
            pass
    return out


def find_table(tables_dir, stem):
    for ext in ('.csv.gz', '.csv'):
        p = Path(tables_dir) / (stem + ext)
        if p.exists():
            return p
    raise SystemExit(f'table {stem}(.csv.gz|.csv) not found in {tables_dir}')


def load_passes(path):
    if str(path).endswith('.json'):
        lanes = json.load(open(path))['lanes']
        return [dict(pass_=L['pass'], t_start=float(L['t_start']), t_end=float(L['t_end']),
                     surface=L.get('surface', 'asphalt'), direction=L.get('direction', '')) for L in lanes]
    rows = list(csv.DictReader(open(path)))
    return [dict(pass_=r['pass'], t_start=float(r['t_start']), t_end=float(r['t_end']),
                 surface=r.get('surface', ''), direction=r.get('direction', '')) for r in rows]


def cumdist(x, y):
    return np.r_[0.0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]


def trapz_window(t, y, ta, tb):
    """Integral of y over [ta, tb] (linear interpolation at the edges)."""
    m = (t > ta) & (t < tb)
    tt = np.r_[ta, t[m], tb]
    yy = np.r_[np.interp(ta, t, y), y[m], np.interp(tb, t, y)]
    return float(np.trapz(yy, tt))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--tables', required=True)
    ap.add_argument('--passes', required=True)
    ap.add_argument('--out', required=True, type=Path)
    ap.add_argument('--frames', default=None, help='media/d435_color_frames.csv.gz (frame, t_bag, t)')
    ap.add_argument('--config', default=None, help='JSON {"tables": {...}, "columns": {...}} overriding the defaults')
    ap.add_argument('--patch-m', type=float, default=1.5)
    ap.add_argument('--spacing', type=float, default=0.3)
    ap.add_argument('--band', type=float, nargs=2, default=[1.0, 20.0])
    ap.add_argument('--view-min', type=float, default=1.0, help='nearest ground ahead that the camera sees (m)')
    ap.add_argument('--view-max', type=float, default=5.0, help='farthest useful ground ahead (m)')
    ap.add_argument('--trim-m', type=float, default=1.0, help='skip patches this close to the pass ends (m)')
    add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs([a.out], overwrite=a.overwrite)

    cfg = json.load(open(a.config)) if a.config else {}
    tabs = {**DEFAULT_TABLES, **cfg.get('tables', {})}
    cols = {k: {**DEFAULT_COLUMNS[k], **cfg.get('columns', {}).get(k, {})} for k in DEFAULT_COLUMNS}
    T = {k: read_table(find_table(a.tables, s)) for k, s in tabs.items()}
    g = lambda k, c: T[k][cols[k][c]]
    od_t, od_x, od_y, od_yaw, od_v = g('odom', 't'), g('odom', 'x'), g('odom', 'y'), g('odom', 'yaw'), g('odom', 'v')
    im_t, az, gx, gy = g('imu', 't'), g('imu', 'az'), g('imu', 'gx'), g('imu', 'gy')
    fb_t, il, ir = g('feedback', 't'), g('feedback', 'i_left'), g('feedback', 'i_right')
    pw_t, vb, itot, idrv = g('power', 't'), g('power', 'v_batt'), g('power', 'i_total'), g('power', 'i_drive')
    fs = 1.0 / np.median(np.diff(im_t))
    frames = None
    if a.frames:
        fr = read_table(a.frames)
        frames = (fr['frame'], fr['t'])

    a.out.mkdir(parents=True, exist_ok=True)
    rows, used = [], []
    for P in load_passes(a.passes):
        m = (od_t >= P['t_start']) & (od_t <= P['t_end'])
        t, x, y, yaw, v = od_t[m], od_x[m], od_y[m], od_yaw[m], od_v[m]
        s = cumdist(x, y)
        centres = np.arange(a.trim_m + a.patch_m / 2, s[-1] - a.trim_m - a.patch_m / 2 + 1e-9, a.spacing)
        used.append(dict(pass_=P['pass_'], surface=P['surface'], direction=P['direction'], t_start=P['t_start'],
                         t_end=P['t_end'], path_m=round(float(s[-1]), 2), n_patches=len(centres)))
        for k, sc in enumerate(centres):
            ta, tc, tb = np.interp([sc - a.patch_m / 2, sc, sc + a.patch_m / 2], s, t)
            half = (tb - ta) / 2
            mz = float(np.ravel(compute_mz(az, im_t, fs, half, [tc], freq_band=tuple(a.band), smooth=False))[0])
            mz15 = float(np.ravel(compute_mz(az, im_t, fs, half, [tc], freq_band=(1.0, 15.0), smooth=False))[0])
            mo = float(np.ravel(compute_momega(gx, gy, im_t, half, [tc], smooth=False))[0])
            vbf = np.interp(fb_t, pw_t, vb)
            mp_motor = trapz_window(fb_t, vbf * (il + ir), ta, tb)
            mp_tot = trapz_window(pw_t, vb * itot, ta, tb)
            mp_drv = trapz_window(pw_t, vb * idrv, ta, tb)
            n_imu = int(((im_t >= ta) & (im_t <= tb)).sum())
            n_fb = int(((fb_t >= ta) & (fb_t <= tb)).sum())
            n_pw = int(((pw_t >= ta) & (pw_t <= tb)).sum())
            row = dict(pass_=P['pass_'], surface=P['surface'], direction=P['direction'], patch=k,
                       s_centre_m=round(float(sc), 3), t_start=round(float(ta), 4), t_centre=round(float(tc), 4),
                       t_end=round(float(tb), 4), duration_s=round(float(tb - ta), 3),
                       x=round(float(np.interp(tc, t, x)), 3), y=round(float(np.interp(tc, t, y)), 3),
                       yaw=round(float(np.interp(tc, t, np.unwrap(yaw))), 4),
                       speed=round(float(a.patch_m / (tb - ta)), 4),
                       Mz=round(mz, 6), Mz_1_15=round(mz15, 6), Momega=round(mo, 6),
                       Mp_motor_J=round(mp_motor, 3), Mp_mcu_total_J=round(mp_tot, 3), Mp_mcu_drive_J=round(mp_drv, 3),
                       n_imu=n_imu, n_feedback=n_fb, n_power=n_pw)
            if frames is not None:
                # robot position along the path when the patch centre is view_min..view_max ahead
                s_robot_far, s_robot_near = sc - a.view_max, sc - a.view_min
                if s_robot_near < 0:
                    row.update(frame_first=-1, frame_last=-1, frame_best=-1, n_frames=0)
                else:
                    t_far = np.interp(max(s_robot_far, 0.0), s, t); t_near = np.interp(s_robot_near, s, t)
                    fm = (frames[1] >= t_far) & (frames[1] <= t_near)
                    idx = frames[0][fm].astype(int)
                    t_best = np.interp(sc - (a.view_min + 2.0), s, t) if sc - (a.view_min + 2.0) >= 0 else t_near
                    best = int(frames[0][np.argmin(np.abs(frames[1] - t_best))])
                    row.update(frame_first=int(idx.min()) if idx.size else -1, frame_last=int(idx.max()) if idx.size else -1,
                               frame_best=best, n_frames=int(idx.size))
            rows.append(row)

    with open(a.out / 'patches.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    with open(a.out / 'passes_used.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(used[0])); w.writeheader(); w.writerows(used)
    summ = {'method': {k: getattr(a, k) for k in ('patch_m', 'spacing', 'band', 'view_min', 'view_max', 'trim_m')},
            'imu_rate_hz': round(float(fs), 2), 'n_patches': len(rows), 'per_pass': {}}
    for P in used:
        R = [r for r in rows if r['pass_'] == P['pass_']]
        summ['per_pass'][P['pass_']] = {k: dict(median=round(float(np.median([r[k] for r in R])), 4),
                                                 p10=round(float(np.percentile([r[k] for r in R], 10)), 4),
                                                 p90=round(float(np.percentile([r[k] for r in R], 90)), 4))
                                        for k in ('Mz', 'Mz_1_15', 'Momega', 'Mp_motor_J', 'Mp_mcu_total_J', 'speed')}
        summ['per_pass'][P['pass_']]['n'] = len(R)
    json.dump(summ, open(a.out / 'label_summary.json', 'w'), indent=1)
    print(json.dumps(summ, indent=1))


if __name__ == '__main__':
    main()

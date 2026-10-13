#!/usr/bin/env python3
"""Trajectory-cost labels from a REAL Jackal outdoor session (supervisor's input/output list,
docs/field/PAPER_INPUTS_OUTPUTS.md), per 1.5 m patch (Fortin et al.) and per 2.5 m segment (trajectory model).

Real robot data, offline, numpy only (+ the repo's label code, ml/terrain_costs/labels.py, as in the simulation).
Units: SI. All streams on the ROBOT clock (header stamps; cmd_vel has only bag-receive time, also robot clock).

Per unit (patch or segment), over the time the robot takes to cover it along the wheel-odometry path:
  T_s                time
  E_batt_J           ∫ V_batt · I_total dt          (MCU power topic, 1 Hz, linearly interpolated)
  E_batt_drive_J     E_batt_J − P_idle · T_s        (P_idle = mean battery power in the session's idle windows)
  E_motor_J          ∫ V_batt · (I_left + I_right) dt   (motor feedback, 50 Hz; V_batt interpolated)
  Mz, Mz_1_15        ln(1 + band power of IMU data_raw a_z), 1–20 Hz (declared: 50 Hz IMU) and 1–15 Hz (sim band)
  Momega             mean roll/pitch-rate norm (data_raw gyro)
  v_ref              mean commanded speed (joy_teleop/cmd_vel linear.x, zero-order hold)
  v_wheel            mean wheel-odometry speed (platform/odom vx);  dV_wheel = v_ref − v_wheel
                     (wheel odometry CANNOT see slip: dV_wheel is not the true speed loss)
  roll/pitch         max |roll|, max |pitch| (deg) from imu_0/data orientation if present, else from the low-passed
                     data_raw gravity vector (stated in the output);  mean pitch (signed, for slope)
  gyro peak          max |gx|, max |gy| (rad/s)
  d_min_front_m      closest return AHEAD (x > 0) 0.25-2.5 m above the LOCAL ground (excludes the operator behind)
  d_min_m            closest LiDAR return > --obs-height above the local ground and > --self-radius from the sensor
                     (scans inside the unit; LiDAR at base_link per robot.yaml, mount not measured)
  area_new_m2        new 0.5 m ground cells first seen by the LiDAR within --area-range m during the unit
                     (cumulative from the pass start; cells placed with the odometry pose)
  flags              slow (v_wheel < --slow), turning (|Δheading| > --turn-deg over the unit), short (incomplete)
Units are laid along each pass (passes.csv / summary.json); with --all-motion also along every motion stretch of
the session (> 0.05 m/s), so slow/turning driving is kept and flagged, never dropped.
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
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1].parent))
from build_outdoor_patch_labels import cumdist, find_table, load_passes, read_table, trapz_window  # noqa: E402
from ml.terrain_costs.labels import compute_momega, compute_mz, gaussian_smooth_1d  # noqa: E402
from register_sessions_lidar import local_ground  # noqa: E402

TABLES = {'odom': 'platform__odom', 'imu': 'sensors__imu_0__data_raw', 'imu_q': 'sensors__imu_0__data',
          'feedback': 'platform__motors__feedback', 'power': 'platform__mcu__status__power',
          'cmd': 'joy_teleop__cmd_vel'}


def maybe_table(d, stem):
    try:
        return read_table(find_table(d, stem))
    except SystemExit:
        return None


def euler_from_q(qx, qy, qz, qw):
    roll = np.degrees(np.arctan2(2 * (qw * qx + qy * qz), 1 - 2 * (qx * qx + qy * qy)))
    pitch = np.degrees(np.arcsin(np.clip(2 * (qw * qy - qz * qx), -1, 1)))
    return roll, pitch


def tilt_from_accel(t, ax, ay, az, tau=2.0):
    """Roll/pitch (deg) of the gravity direction from a ~tau-s moving average of raw acceleration."""
    fs = 1.0 / np.median(np.diff(t)); k = max(1, int(round(tau * fs)))
    ker = np.ones(k) / k
    gx, gy, gz = (np.convolve(a, ker, mode='same') for a in (ax, ay, az))
    return np.degrees(np.arctan2(gy, gz)), np.degrees(np.arctan2(-gx, np.hypot(gy, gz)))


class Lidar:
    """Scans (index csv: file,t,...; npz with xyz in the sensor frame) → per-unit d_min and new ground cells."""

    def __init__(self, index_csv, npz_dir, obs_height, self_radius, area_range, cell):
        rows = list(csv.DictReader(open(index_csv)))
        self.t = np.array([float(r['t']) for r in rows]); self.files = [r['file'] for r in rows]
        self.dir = Path(npz_dir); self.obs_h, self.self_r, self.R, self.cell = obs_height, self_radius, area_range, cell
        self.cache = {}

    def scan(self, i):
        if i not in self.cache:
            self.cache = {i: np.load(self.dir / f'{self.files[i]}.npz')['xyz'].astype(float)}
        return self.cache[i]

    def unit(self, ta, tb, pose_fn, seen):
        """d_min over scans in [ta, tb]; adds ground cells to `seen` (set), returns (d_min, n_new, n_scans)."""
        idx = np.where((self.t >= ta) & (self.t <= tb))[0]
        d_min, n_new, d_front = np.inf, 0, np.inf
        for i in idx:
            p = self.scan(i)
            r = np.hypot(p[:, 0], p[:, 1]); ok = (r > self.self_r) & np.isfinite(r)
            p, r = p[ok], r[ok]
            near = r < 3.0
            ground = np.percentile(p[near, 2], 10) if near.sum() > 50 else np.percentile(p[:, 2], 5)
            obst = p[:, 2] > ground + self.obs_h
            if obst.any():
                d_min = min(d_min, float(r[obst].min()))
            # forward-only obstacle distance (2026-10-11): the closest all-around return is the operator walking BEHIND
            # the robot in 78-92 % of scans (data audit); local ground (slopes, curbs), height 0.25-2.5 m, x > 0
            hl = p[:, 2] - local_ground(p); fo = (p[:, 0] > 0) & (hl > self.obs_h) & (hl < 2.5)
            if fo.any():
                d_front = min(d_front, float(r[fo].min()))
            g = (np.abs(p[:, 2] - ground) < 0.15) & (r < self.R)
            x, y, yaw = pose_fn(self.t[i])
            c, s = np.cos(yaw), np.sin(yaw)
            gx = x + c * p[g, 0] - s * p[g, 1]; gy = y + s * p[g, 0] + c * p[g, 1]
            cells = set(zip(np.floor(gx / self.cell).astype(int).tolist(), np.floor(gy / self.cell).astype(int).tolist()))
            n_new += len(cells - seen); seen |= cells
        self.last_front = d_front if np.isfinite(d_front) else None
        return (d_min if np.isfinite(d_min) else None), n_new, len(idx)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--tables', required=True)
    ap.add_argument('--passes', required=True, help='passes.csv (pass,t_start,t_end,surface,direction) or summary.json')
    ap.add_argument('--idle', nargs='+', required=True, metavar='T0:T1', help='idle windows (robot-clock unix s)')
    ap.add_argument('--session', required=True)
    ap.add_argument('--out', required=True, type=Path)
    ap.add_argument('--lidar-index', default=None); ap.add_argument('--lidar-npz', default=None)
    ap.add_argument('--frames', default=None, help='media/d435_color_frames.csv.gz (frame,t_bag,t)')
    ap.add_argument('--all-motion', action='store_true')
    ap.add_argument('--band', type=float, nargs=2, default=[1.0, 20.0])
    ap.add_argument('--slow', type=float, default=0.3); ap.add_argument('--turn-deg', type=float, default=15.0)
    ap.add_argument('--obs-height', type=float, default=0.25); ap.add_argument('--self-radius', type=float, default=0.5)
    ap.add_argument('--area-range', type=float, default=10.0); ap.add_argument('--cell', type=float, default=0.5)
    ap.add_argument('--view-min', type=float, default=1.0); ap.add_argument('--view-max', type=float, default=3.0)
    ap.add_argument('--smooth-sigma-points', type=float, default=0.0,
                    help='paper §III-C: discretised Gaussian N(0, s^2) over consecutive 1.5 m patch labels of each run '
                         '(0.5 = paper). Applied to Mz, Mz_1_15, Momega and the energies; raw values kept as *_raw. 0 = off')
    add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs([a.out / f'{a.session}_meta.json', a.out / f'{a.session}_patch_1p5m.csv', a.out / f'{a.session}_segment_2p5m.csv'], overwrite=a.overwrite)

    T = {k: maybe_table(a.tables, s) for k, s in TABLES.items()}
    for k in ('odom', 'imu', 'feedback', 'power'):
        if T[k] is None:
            raise SystemExit(f'required table {TABLES[k]} missing')
    od, im, fb, pw, cmd = T['odom'], T['imu'], T['feedback'], T['power'], T['cmd']
    ot = od['t']; fs = 1.0 / np.median(np.diff(im['t']))
    vb = np.interp(fb['t'], pw['t'], pw['measured_voltages.0'])
    P_tot = pw['measured_voltages.0'] * pw['measured_currents.0']; P_mot = vb * (fb['drivers.0.current'] + fb['drivers.1.current'])
    idle = []
    for w in a.idle:
        t0, t1 = map(float, w.split(':')); m = (pw['t'] >= t0) & (pw['t'] <= t1)
        idle.append(dict(t0=t0, t1=t1, n=int(m.sum()), P_W=round(float(P_tot[m].mean()), 2)))
    P_idle = float(np.average([w['P_W'] for w in idle], weights=[w['n'] for w in idle]))
    if T['imu_q'] is not None and 'qw' in T['imu_q'] or (T['imu_q'] is not None and 'orientation.w' in T['imu_q']):
        q = T['imu_q']; k = (lambda n: q[n] if n in q else q['orientation.' + n[1]])
        roll, pitch = euler_from_q(k('qx'), k('qy'), k('qz'), k('qw')); tilt_t, tilt_src = q['t'], 'imu_0/data orientation'
    else:
        roll, pitch = tilt_from_accel(im['t'], im['ax'], im['ay'], im['az']); tilt_t, tilt_src = im['t'], 'data_raw gravity (2 s mean)'
    if cmd is not None:
        ct = cmd['t'] if 't' in cmd else cmd['t_bag']; cv = cmd['linear.x']
    lid = Lidar(a.lidar_index, a.lidar_npz, a.obs_height, a.self_radius, a.area_range, a.cell) if a.lidar_index else None
    frames = read_table(a.frames) if a.frames else None

    runs = [dict(P, kind='pass') for P in load_passes(a.passes)]
    if a.all_motion:   # every motion stretch (> 0.05 m/s, gaps < 2 s merged), kept and flagged
        mv = np.abs(od['vx']) > 0.05; i, n = 0, len(ot); k = 0
        while i < n:
            if not mv[i]: i += 1; continue
            j = i
            while j + 1 < n and (mv[j + 1] or (ot[j + 1] - ot[j] < 2 and np.any(mv[j + 1:j + 100]))): j += 1
            if ot[j] - ot[i] > 3:
                runs.append(dict(pass_=f'M{k:02d}', t_start=float(ot[i]), t_end=float(ot[j]), surface='', direction='', kind='motion')); k += 1
            i = j + 1

    a.out.mkdir(parents=True, exist_ok=True)
    out = {'patch_1.5m': [], 'segment_2.5m': []}
    for R in runs:
        m = (ot >= R['t_start']) & (ot <= R['t_end'])
        t, x, y, yaw = ot[m], od['x'][m], od['y'][m], np.unwrap(od['yaw'][m])
        if len(t) < 10: continue
        s = cumdist(x, y)
        pose = lambda tq: (float(np.interp(tq, t, x)), float(np.interp(tq, t, y)), float(np.interp(tq, t, yaw)))
        for name, L, step in (('patch_1.5m', 1.5, 0.3), ('segment_2.5m', 2.5, 2.5)):
            seen = set()
            starts = np.arange(0, s[-1] - L + 1e-9, step) if name == 'segment_2.5m' else np.arange(0, s[-1] - L + 1e-9, step)
            if name == 'segment_2.5m' and s[-1] - (starts[-1] + L if len(starts) else 0) > 0.3:
                starts = np.r_[starts, starts[-1] + L] if len(starts) else np.array([0.0])
            for k, s0 in enumerate(starts):
                s1 = min(s0 + L, s[-1]); ta, tb = np.interp([s0, s1], s, t); half = (tb - ta) / 2; tc = (ta + tb) / 2
                if tb - ta < 0.2: continue
                row = dict(session=a.session, run=R['pass_'], kind=R['kind'], surface=R['surface'], direction=R['direction'],
                           unit=k, s0_m=round(float(s0), 2), length_m=round(float(s1 - s0), 2),
                           t_start=round(float(ta), 3), t_end=round(float(tb), 3), T_s=round(float(tb - ta), 3))
                spatial_center_t = float(np.interp((s0 + s1) / 2, s, t))
                row['spatial_center_t'] = spatial_center_t
                row['imu_center_t'] = float(tc)
                row['x'], row['y'], row['yaw'] = (round(v, 3) for v in pose(spatial_center_t))
                E = trapz_window(pw['t'], P_tot, ta, tb)
                from ml.energy.status import energy_record, subtract_idle
                drive_energy = subtract_idle(energy_record(E, 'terminal_VI_estimate'), P_idle, tb - ta)['joules']
                row.update(E_batt_J=round(E, 2), E_batt_drive_J=round(drive_energy, 2),
                           E_motor_J=round(trapz_window(fb['t'], P_mot, ta, tb), 2))
                row['Mz'] = round(float(np.ravel(compute_mz(im['az'], im['t'], fs, half, [tc], freq_band=tuple(a.band), smooth=False))[0]), 5)
                row['Mz_1_15'] = round(float(np.ravel(compute_mz(im['az'], im['t'], fs, half, [tc], freq_band=(1.0, 15.0), smooth=False))[0]), 5)
                row['Momega'] = round(float(np.ravel(compute_momega(im['gx'], im['gy'], im['t'], half, [tc], smooth=False))[0]), 5)
                vw = (s1 - s0) / (tb - ta); row['v_wheel'] = round(float(vw), 4)
                if cmd is not None:
                    mm = (ct >= ta) & (ct <= tb)
                    vr = float(cv[mm].mean()) if mm.any() else float(np.interp(tc, ct, cv))
                    row.update(v_ref=round(vr, 4), dV_wheel=round(vr - vw, 4))
                mt = (tilt_t >= ta) & (tilt_t <= tb); mi = (im['t'] >= ta) & (im['t'] <= tb)
                row.update(roll_max_deg=round(float(np.abs(roll[mt]).max()), 2), pitch_max_deg=round(float(np.abs(pitch[mt]).max()), 2),
                           pitch_mean_deg=round(float(pitch[mt].mean()), 2), gx_peak=round(float(np.abs(im['gx'][mi]).max()), 4),
                           gy_peak=round(float(np.abs(im['gy'][mi]).max()), 4))
                dh = float(np.degrees(np.interp(tb, t, yaw) - np.interp(ta, t, yaw)))
                row.update(dheading_deg=round(dh, 1), flag_slow=int(vw < a.slow), flag_turning=int(abs(dh) > a.turn_deg),
                           flag_short=int(s1 - s0 < L - 1e-6))
                if lid is not None:
                    dmin, nnew, nsc = lid.unit(ta, tb, pose, seen)
                    row.update(d_min_m=None if dmin is None else round(dmin, 3), d_min_front_m=None if lid.last_front is None else round(lid.last_front, 3),
                               area_new_m2=round(nnew * a.cell ** 2, 2), lidar_scans=nsc)
                if frames is not None:
                    sc = (s0 + s1) / 2; near, far = sc - a.view_min, sc - a.view_max
                    if near >= 0:
                        tn, tf_ = np.interp(near, s, t), np.interp(max(far, 0), s, t)
                        fm = (frames['t'] >= tf_) & (frames['t'] <= tn); idx = frames['frame'][fm]
                        row.update(frame_first=int(idx.min()) if idx.size else -1, frame_last=int(idx.max()) if idx.size else -1,
                                   frame_best=int(frames['frame'][np.argmin(np.abs(frames['t'] - np.interp(sc - (a.view_min + a.view_max) / 2, s, t)))]) if sc - (a.view_min + a.view_max) / 2 >= 0 else -1)
                    else:
                        row.update(frame_first=-1, frame_last=-1, frame_best=-1)
                out[name].append(row)
    if a.smooth_sigma_points > 0:                     # smooth patch labels along each run (paper N(0, 0.5^2))
        rows = out['patch_1.5m']; cols = ('Mz', 'Mz_1_15', 'Momega', 'E_batt_J', 'E_batt_drive_J', 'E_motor_J')
        for run in sorted({r['run'] for r in rows}):
            idx = [i for i, r in enumerate(rows) if r['run'] == run]
            for c in cols:
                raw = np.array([rows[i][c] for i in idx], float)
                sm = gaussian_smooth_1d(raw, a.smooth_sigma_points)
                for i, v0, v in zip(idx, raw, sm):
                    rows[i][c + '_raw'] = v0; rows[i][c] = round(float(v), 5)
    for name, rows in out.items():
        keys = []
        for r in rows:
            keys += [k for k in r if k not in keys]
        with open(a.out / f'{a.session}_{name.replace(".", "p")}.csv', 'w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(rows)
    meta = dict(session=a.session, tables=a.tables, passes=a.passes, idle_windows=idle, P_idle_W=round(P_idle, 2),
                imu_rate_hz=round(float(fs), 2), tilt_source=tilt_src, mz_band_hz=a.band, cmd_vel=cmd is not None,
                lidar=a.lidar_index is not None, counts={k: len(v) for k, v in out.items()},
                settings={k: getattr(a, k) for k in ('slow', 'turn_deg', 'obs_height', 'self_radius', 'area_range', 'cell', 'view_min', 'view_max', 'all_motion', 'smooth_sigma_points')})
    from ml.energy.status import field_energy_metadata
    meta['energy_validity'] = field_energy_metadata()
    json.dump(meta, open(a.out / f'{a.session}_meta.json', 'w'), indent=1)
    print(json.dumps(meta, indent=1))


if __name__ == '__main__':
    main()

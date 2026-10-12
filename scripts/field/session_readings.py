#!/usr/bin/env python3
"""Plain readings from the REAL Jackal sessions (s1, s2, s3 R1, s3 R2). Light (numpy), read-only.

Per recording, from datasets/field/*/tables (clean_v1):
  sensor rates (IMU, odometry, battery power, GPS, camera frames from camera_info);
  driving: duration, odometry distance, speed while moving (median / p90 / max), joystick command range;
  GPS: fix quality (GGA 1 = plain GPS, 2 = DGPS, 4/5 = RTK), satellites, HDOP, the receiver's own σ, and the
       practical error: GPS track vs wheel odometry, rigid 2-D fit in 60 s moving windows (odometry drift is
       small over 60 s, so the residual is mostly GPS error);
  battery: voltage and BMS % at start/end, power at idle and while moving;
  front camera: ground length of one image row at 1, 2, 5 and 10 m (D435 fy from camera_info, mount 0.452 m,
       3.7° up, config/field/camera/j100_0751_d435_mount_DEPTH_20261011.json), for comparison with the paper
       (2.34 mm at 1 m, 14.38 cm at 10 m) and the drone (~1.3 cm/px, results/20261009_s3_verification).
Writes results/20261012_session_readings/{READINGS.md, readings.json}.
"""
import gzip
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]; F = ROOT / 'datasets/field'; OUT = ROOT / 'results/20261012_session_readings'
REC = {'s1 (26 Sep, asphalt)': F / '20260926_jackal_outdoor_s1/clean_v1/tables',
       's2 (4 Oct, grass/gravel)': F / '20261004_jackal_outdoor_s2/20261004T215917Z_j100_0751_s2_grass_gravel_clean_v1/tables',
       's3 R1 (7 Oct, mixed)': F / '20261007_jackal_outdoor_s3/20261007T212358Z_j100_0751_s3_clean_v1/tables',
       's3 R2 (7 Oct, mixed)': F / '20261007_jackal_outdoor_s3/20261007T220054Z_j100_0751_s3_clean_v1/tables'}


def load(p, cols):
    with gzip.open(p, 'rt') as fh:
        head = fh.readline().strip().split(',')
        if not all(c in head for c in cols):                 # empty table (s2 has no GGA sentences)
            return {c: np.array([np.nan]) for c in cols}
        idx = [head.index(c) for c in cols]; rows = []
        for line in fh:
            v = line.rstrip('\n').split(',')
            try:
                rows.append([float(v[i]) if v[i] not in ('', 'True', 'False') else (1.0 if v[i] == 'True' else 0.0 if v[i] == 'False' else np.nan) for i in idx])
            except (ValueError, IndexError):
                continue
    a = np.array(rows, float); return {c: a[:, k] for k, c in enumerate(cols)}


def rate(t):
    return float(1 / np.median(np.diff(t))) if len(t) > 2 else float('nan')


def enu(lat, lon, lat0, lon0):
    R = 6378137.0; return np.radians(lon - lon0) * R * np.cos(np.radians(lat0)), np.radians(lat - lat0) * R


def rigid_rms(A, B):
    a, b = A - A.mean(0), B - B.mean(0); U, _, Vt = np.linalg.svd(a.T @ b); D = np.diag([1, np.sign(np.linalg.det(U @ Vt))])
    Rm = U @ D @ Vt; return float(np.sqrt(np.mean(np.sum((a @ Rm - b) ** 2, 1))))


def main():
    OUT.mkdir(parents=True, exist_ok=True); res = {}
    cam = json.load(open(ROOT / 'config/field/camera/j100_0751_d435_mount_DEPTH_20261011.json'))
    for name, T in REC.items():
        r = {}
        od = load(T / 'platform__odom.csv.gz', ['t', 'x', 'y', 'vx'])
        im = load(T / 'sensors__imu_0__data_raw.csv.gz', ['t'])
        pw = load(T / 'platform__mcu__status__power.csv.gz', ['t', 'measured_voltages.0', 'measured_currents.0'])
        gp = load(T / 'sensors__gps_0__fix.csv.gz', ['t', 'status.status', 'latitude', 'longitude', 'position_covariance.0'])
        gga = load(T / 'gnss_gga_reassembled.csv.gz', ['quality', 'sats', 'hdop'])
        bms = load(T / 'platform__bms__state.csv.gz', ['t', 'voltage', 'percentage'])
        ci = load(T / 'sensors__camera_0__color__camera_info.csv.gz', ['t', 'k.4'])
        r['rates_hz'] = dict(imu=rate(im['t']), odometry=rate(od['t']), battery_power=rate(pw['t']), gps=rate(gp['t']), camera_info=rate(ci['t']))
        mv = np.abs(od['vx']) > 0.05; d = np.r_[0, np.hypot(np.diff(od['x']), np.diff(od['y']))]
        r['driving'] = dict(duration_min=float((od['t'][-1] - od['t'][0]) / 60), moving_min=float(mv.sum() / r['rates_hz']['odometry'] / 60),
                            distance_m=float(d[mv].sum()), speed_median=float(np.median(np.abs(od['vx'][mv]))),
                            speed_p90=float(np.percentile(np.abs(od['vx'][mv]), 90)), speed_max=float(np.abs(od['vx']).max()))
        P = pw['measured_voltages.0'] * pw['measured_currents.0']; vmov = np.interp(pw['t'], od['t'], mv.astype(float)) > 0.5
        r['battery'] = dict(V_start=float(bms['voltage'][0]), V_end=float(bms['voltage'][-1]), pct_start=float(100 * bms['percentage'][0]),
                            pct_end=float(100 * bms['percentage'][-1]), P_idle_W=float(np.median(P[~vmov])) if (~vmov).any() else None,
                            P_moving_W=float(np.median(P[vmov])) if vmov.any() else None)
        ok = np.isfinite(gp['latitude']) & (gp['status.status'] >= 0)
        q = gga['quality'][np.isfinite(gga['quality'])]
        r['gps'] = dict(fix_share=float(ok.mean()), status_values=sorted({int(s) for s in gp['status.status'] if np.isfinite(s)}),
                        gga_quality={int(k): int((q == k).sum()) for k in np.unique(q)} or {'none recorded': 0}, sats_median=float(np.nanmedian(gga['sats'])),
                        hdop_median=float(np.nanmedian(gga['hdop'])), receiver_sigma_m=float(np.sqrt(np.nanmedian(gp['position_covariance.0'][ok]))),
                        rtk=bool(np.isin(q, [4, 5]).any()))
        g = {k: v[ok] for k, v in gp.items()}; ex, ny = enu(g['latitude'], g['longitude'], g['latitude'][0], g['longitude'][0])
        ox, oy, ov = np.interp(g['t'], od['t'], od['x']), np.interp(g['t'], od['t'], od['y']), np.abs(np.interp(g['t'], od['t'], od['vx']))
        res_w = []
        for t0 in np.arange(g['t'][0], g['t'][-1] - 60, 30):
            m = (g['t'] >= t0) & (g['t'] < t0 + 60) & (ov > 0.05)
            if m.sum() > 50 and np.ptp(ox[m]) + np.ptp(oy[m]) > 10:
                res_w.append(rigid_rms(np.c_[ex[m], ny[m]], np.c_[ox[m], oy[m]]))
        r['gps']['vs_odometry_60s_rms_m'] = dict(n_windows=len(res_w), median=float(np.median(res_w)) if res_w else None,
                                                 p90=float(np.percentile(res_w, 90)) if res_w else None)
        res[name] = r
    fy = float(np.median(ci['k.4'])); h = 0.452; tilt = np.radians(3.7)
    def row_len(dist):          # ground length covered by one image row at horizontal distance dist
        ang = np.arctan2(h, dist) + tilt                       # depression angle below the optical axis (camera tilted up)
        a1 = np.arctan2(h, dist) - 1 / fy
        return float(h / np.tan(a1) - dist)
    front = {f'{d_} m': row_len(d_) for d_ in (1, 2, 5, 10)}
    res['front_camera_row_length_m'] = dict(fy_px=fy, height_m=h, values=front, paper_zed_x={'1 m': 0.00234, '10 m': 0.1438}, drone_gsd_m=0.013)
    json.dump(res, open(OUT / 'readings.json', 'w'), indent=1)
    L = ['# Session readings — REAL Jackal j100_0751 (from the recorded topics)', '', f'Script: `scripts/field/session_readings.py`. Raw: `readings.json`.', '',
         '| | ' + ' | '.join(REC) + ' |', '|---|' + '---|' * len(REC)]
    def line(label, f):
        L.append(f'| {label} | ' + ' | '.join(f(res[n]) for n in REC) + ' |')
    line('IMU rate (Hz)', lambda r: f"{r['rates_hz']['imu']:.0f}"); line('odometry rate (Hz)', lambda r: f"{r['rates_hz']['odometry']:.0f}")
    line('battery power rate (Hz)', lambda r: f"{r['rates_hz']['battery_power']:.1f}"); line('GPS rate (Hz)', lambda r: f"{r['rates_hz']['gps']:.0f}")
    line('recording / moving (min)', lambda r: f"{r['driving']['duration_min']:.0f} / {r['driving']['moving_min']:.0f}")
    line('distance driven (m)', lambda r: f"{r['driving']['distance_m']:.0f}")
    line('speed median / p90 / max (m/s)', lambda r: f"{r['driving']['speed_median']:.2f} / {r['driving']['speed_p90']:.2f} / {r['driving']['speed_max']:.2f}")
    line('battery V start→end', lambda r: f"{r['battery']['V_start']:.1f}→{r['battery']['V_end']:.1f}")
    line('BMS % start→end', lambda r: f"{r['battery']['pct_start']:.0f}→{r['battery']['pct_end']:.0f}")
    line('power idle / moving (W)', lambda r: f"{r['battery']['P_idle_W'] or float('nan'):.0f} / {r['battery']['P_moving_W'] or float('nan'):.0f}")
    line('GPS fix quality (GGA count)', lambda r: ', '.join(f'{k}:{v}' for k, v in r['gps']['gga_quality'].items()))
    line('RTK?', lambda r: 'yes' if r['gps']['rtk'] else ('**no**' if r['gps']['gga_quality'] != {'none recorded': 0} else '**no** (receiver σ)'))
    line('satellites / HDOP', lambda r: (f"{r['gps']['sats_median']:.0f} / {r['gps']['hdop_median']:.2f}" if np.isfinite(r['gps']['sats_median']) else 'not recorded'))
    line('receiver σ (m)', lambda r: f"{r['gps']['receiver_sigma_m']:.1f}")
    line('GPS vs odometry, 60 s windows: median / p90 RMS (m)', lambda r: (f"{r['gps']['vs_odometry_60s_rms_m']['median']:.2f} / {r['gps']['vs_odometry_60s_rms_m']['p90']:.2f}" if r['gps']['vs_odometry_60s_rms_m']['median'] is not None else '–'))
    L += ['', 'GGA quality: 1 = plain GPS, 2 = DGPS/SBAS, 4 = RTK fixed, 5 = RTK float.', '',
          '## Front camera vs drone: how much ground one pixel row covers', '',
          f'D435 fy = {fy:.0f} px, mount 0.452 m. Drone ≈ 0.013 m/px everywhere.', '', '| distance | Jackal D435 | paper ZED X (Warthog) |', '|---|---|---|']
    for k, v in front.items():
        L.append(f"| {k} | {v * 100:.1f} cm | {({'1 m': '0.23 cm', '10 m': '14.4 cm'}).get(k, '–')} |")
    (OUT / 'READINGS.md').write_text('\n'.join(L) + '\n'); print('\n'.join(L))


if __name__ == '__main__':
    main()

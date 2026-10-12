#!/usr/bin/env python3
"""Analyse a cleaned outdoor session (output of extract_outdoor_session.py tables).

Lane passes = motion segments >= --min-lane-m with straightness >= 0.9, trimmed to the part
whose heading stays within --max-heading-dev of the pass's initial heading and speed >= 0.3 m/s.
Vibration label proxy = IMU data_raw band power (Welch-style, Hann, 2 s windows, 50 % overlap)
in the declared 1-20 Hz band (50 Hz IMU: Nyquist 25 Hz; the paper's 1-30 Hz is NOT reproducible).
Stationary reference = windows with speed < 0.02 m/s and no motion within +-3 s.

    python3 analyze_outdoor_session.py --clean <clean_dir> [--markers lane_markers.json]
"""

if __package__:
    from .output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
else:
    try:
        from output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
    except ModuleNotFoundError:  # importlib file-based loading from repository tests
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
from pathlib import Path
import argparse
import json
import math
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BAND = (1.0, 20.0)
FS = 50.0
WIN = 100          # 2 s at 50 Hz
C = {'P1': '#2a78d6', 'P2': '#eb6834', 'P3': '#1baf7a', 'P4': '#eda100', 'P5': '#e87ba4', 'P6': '#4a3aa7', 'still': '#898781', 'other': '#c3c2b7'}
INK, INK2, SURF = '#0b0b0b', '#52514e', '#fcfcfb'


def style():
    plt.rcParams.update({
        'figure.facecolor': SURF, 'axes.facecolor': SURF, 'axes.edgecolor': '#898781',
        'axes.labelcolor': INK2, 'xtick.color': INK2, 'ytick.color': INK2, 'text.color': INK,
        'axes.grid': True, 'grid.color': '#e6e5e0', 'grid.linewidth': 0.8, 'axes.spines.top': False,
        'axes.spines.right': False, 'font.size': 11, 'axes.titlesize': 13, 'axes.titleweight': 'bold',
        'legend.frameon': False, 'lines.linewidth': 2, 'savefig.dpi': 160, 'savefig.bbox': 'tight'})


def load(clean, name):
    return pd.read_csv(os.path.join(clean, 'tables', name))


def band_power(sig, lo=BAND[0], hi=BAND[1]):
    x = sig - sig.mean()
    w = np.hanning(len(x))
    spec = np.abs(np.fft.rfft(x * w)) ** 2 / (FS * (w ** 2).sum())
    spec[1:-1] *= 2
    f = np.fft.rfftfreq(len(x), 1 / FS)
    m = (f >= lo) & (f <= hi)
    return float(np.trapz(spec[m], f[m])), f, spec


def windows(imu, t0, t1):
    seg = imu[(imu.t >= t0) & (imu.t <= t1)]
    out = []
    for i in range(0, len(seg) - WIN + 1, WIN // 2):
        w = seg.iloc[i:i + WIN]
        if w.t.iloc[-1] - w.t.iloc[0] > (WIN + 5) / FS:   # skip windows with gaps
            continue
        pz, f, sz = band_power(w.az.to_numpy())
        pg, _, _ = band_power(np.hypot(w.gx, w.gy).to_numpy())
        out.append(dict(t=float(w.t.mean()), az_bp=pz, gxy_bp=pg, f=f, spec=sz))
    return out


def enu(lat, lon, lat0, lon0):
    m = 111320.0
    return (lon - lon0) * m * math.cos(math.radians(lat0)), (lat - lat0) * m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--clean', required=True)
    ap.add_argument('--markers', default=None)
    ap.add_argument('--min-lane-m', type=float, default=40.0)
    ap.add_argument('--max-heading-dev', type=float, default=15.0)
    add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs([Path(a.clean) / 'analysis'], overwrite=a.overwrite)
    out = os.path.join(a.clean, 'analysis')
    os.makedirs(out, exist_ok=True)
    style()

    odom = load(a.clean, 'platform__odom__filtered.csv.gz')
    odom['v'] = np.hypot(odom.vx, odom.vy)
    imu = load(a.clean, 'sensors__imu_0__data_raw.csv.gz')
    gga = load(a.clean, 'gnss_gga_reassembled.csv.gz')
    bms = load(a.clean, 'platform__bms__state.csv.gz')
    segs = pd.read_csv(os.path.join(a.clean, 'passes.csv'))
    t_ref = odom.t.iloc[0]

    # ---- lane passes, trimmed to the straight constant-speed part
    lanes = []
    for _, s in segs.iterrows():
        if s.path_m < a.min_lane_m:
            continue
        o = odom[(odom.t >= s.t_start) & (odom.t <= s.t_end)]
        yaw = np.unwrap(o.yaw.to_numpy())
        ok = (np.abs(np.degrees(yaw - yaw[0])) <= a.max_heading_dev) & (o.v.to_numpy() >= 0.3)
        idx = np.flatnonzero(ok)
        if len(idx) < 50:
            continue
        # longest contiguous run
        runs = np.split(idx, np.flatnonzero(np.diff(idx) > 5) + 1)
        run = max(runs, key=len)
        oo = o.iloc[run[0]:run[-1] + 1]
        path = float(np.sum(np.hypot(np.diff(oo.x), np.diff(oo.y))))
        disp = float(math.hypot(oo.x.iloc[-1] - oo.x.iloc[0], oo.y.iloc[-1] - oo.y.iloc[0]))
        if path < 0.75 * a.min_lane_m or disp / path < 0.9:
            continue
        lanes.append(dict(t_start=float(oo.t.iloc[0]), t_end=float(oo.t.iloc[-1]), path_m=round(path, 2),
                          displacement_m=round(disp, 2), duration_s=round(float(oo.t.iloc[-1] - oo.t.iloc[0]), 2),
                          mean_speed=round(float(oo.v.mean()), 3), speed_sd=round(float(oo.v.std()), 3),
                          heading_deg=round(math.degrees(yaw[run[0]]), 1)))
    lanes = pd.DataFrame(lanes).sort_values('t_start').reset_index(drop=True)
    if len(lanes):
        h0 = lanes.heading_deg.iloc[0]
        lanes.insert(0, 'pass', [f'P{i + 1}' for i in range(len(lanes))])
        lanes['direction'] = ['outbound' if abs(((h - h0) + 180) % 360 - 180) < 90 else 'return'
                              for h in lanes.heading_deg]
        lanes['utc_start'] = pd.to_datetime(lanes.t_start, unit='s', utc=True).astype(str)
        lanes['utc_end'] = pd.to_datetime(lanes.t_end, unit='s', utc=True).astype(str)

    # ---- stationary reference windows
    moving = odom.v.to_numpy() > 0.02
    tm = odom.t.to_numpy()
    mv_t = tm[moving]
    still_ivals, start = [], None
    for t, mv in zip(tm, moving):
        if not mv and start is None:
            start = t
        elif mv and start is not None:
            if t - start > 20:
                still_ivals.append((start + 3, t - 3))
            start = None
    if start is not None and tm[-1] - start > 20:
        still_ivals.append((start + 3, tm[-1] - 3))

    rows, spectra = [], {}
    for ivs, label in [(still_ivals, 'still')] + [([(r.t_start, r.t_end)], r['pass']) for _, r in lanes.iterrows()]:
        ws = [w for s, e in ivs for w in windows(imu, s, e)]
        spectra[label] = np.mean([w['spec'] for w in ws], axis=0) if ws else None
        f = ws[0]['f'] if ws else None
        for w in ws:
            rows.append(dict(group=label, t=w['t'], az_bandpower=w['az_bp'], gyro_xy_bandpower=w['gxy_bp']))
    vib = pd.DataFrame(rows)
    vib.to_csv(os.path.join(out, 'vibration_windows.csv'), index=False, float_format='%.16g')
    stats = vib.groupby('group').agg(n_windows=('az_bandpower', 'size'),
                                     az_median=('az_bandpower', 'median'),
                                     az_q25=('az_bandpower', lambda x: x.quantile(.25)),
                                     az_q75=('az_bandpower', lambda x: x.quantile(.75)),
                                     gyro_median=('gyro_xy_bandpower', 'median')).reset_index()
    rng = np.random.default_rng(0)
    ci = {}
    for g, d in vib.groupby('group'):
        bs = [np.median(rng.choice(d.az_bandpower, len(d))) for _ in range(2000)]
        ci[g] = (float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5)))
    stats['az_median_ci95_lo'] = stats.group.map(lambda g: ci[g][0])
    stats['az_median_ci95_hi'] = stats.group.map(lambda g: ci[g][1])
    still_med = float(stats.loc[stats.group == 'still', 'az_median'].iloc[0]) if 'still' in set(stats.group) else float('nan')
    stats['ratio_to_still'] = stats.az_median / still_med
    stats.to_csv(os.path.join(out, 'vibration_summary.csv'), index=False, float_format='%.16g')

    # ---- GNSS in local metres (origin = start marker if given, else first fix)
    mk = json.load(open(a.markers)) if a.markers else None
    lat0, lon0 = (mk['start']['lat'], mk['start']['lon']) if mk else (gga.lat.iloc[0], gga.lon.iloc[0])
    gga = gga[gga.quality > 0].copy()
    gga['e'], gga['n'] = enu(gga.lat, gga.lon, lat0, lon0)
    gga.to_csv(os.path.join(out, 'gnss_local_enu.csv'), index=False, float_format='%.16g')

    # ---- figures
    def shade(ax):
        for _, r in lanes.iterrows():
            ax.axvspan((r.t_start - t_ref) / 60, (r.t_end - t_ref) / 60, color=C[r['pass']], alpha=0.15, lw=0)
            ax.text((r.t_start - t_ref) / 60, ax.get_ylim()[1], f" {r['pass']}", va='top', color=INK2, fontsize=10)

    fig, ax = plt.subplots(figsize=(11, 3.6))
    ax.plot((odom.t - t_ref) / 60, odom.v, color='#2a78d6', lw=1.2)
    ax.set_ylim(0, max(0.7, odom.v.max() * 1.1))
    shade(ax)
    ax.set_xlabel(f'minutes since {pd.to_datetime(t_ref, unit="s", utc=True).strftime("%H:%M:%S")} UTC')
    ax.set_ylabel('speed (m/s)')
    ax.set_title('Robot speed over the session (filtered odometry); shaded = straight lane passes')
    fig.savefig(os.path.join(out, 'fig1_speed_timeline.png'))
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.5, 7))
    ax.plot(gga.e, gga.n, color=C['other'], lw=1, label='all driving')
    for _, r in lanes.iterrows():
        g = gga[(gga.t_bag >= r.t_start) & (gga.t_bag <= r.t_end)]
        ax.plot(g.e, g.n, color=C[r['pass']], lw=2.5, label=f"{r['pass']} {r['direction']} ({r.path_m:.0f} m)")
    if mk:
        ax.scatter([0], [0], s=90, color=INK, zorder=5, marker='^')
        ax.annotate('start cone', (0, 0), textcoords='offset points', xytext=(8, 6), color=INK)
        if mk.get('end'):
            ee, en = enu(mk['end']['lat'], mk['end']['lon'], lat0, lon0)
            ax.scatter([ee], [en], s=90, color=INK, zorder=5, marker='s')
            ax.annotate('end cone', (ee, en), textcoords='offset points', xytext=(8, 6), color=INK)
    ax.set_aspect('equal')
    ax.set_xlabel('east (m)')
    ax.set_ylabel('north (m)')
    ax.set_title('GNSS track (standalone GPS, ±few m), origin = start cone')
    ax.legend(loc='best')
    fig.savefig(os.path.join(out, 'fig2_gnss_track.png'))
    plt.close(fig)

    order = ['still'] + list(lanes['pass'])
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for i, g in enumerate(order):
        d = vib[vib.group == g].az_bandpower
        jit = (rng.random(len(d)) - 0.5) * 0.35
        ax.scatter(np.full(len(d), i) + jit, d, s=10, color=C.get(g, C['other']), alpha=0.55, lw=0)
        ax.plot([i - 0.3, i + 0.3], [d.median()] * 2, color=INK, lw=2)
    ax.set_yscale('log')
    ax.set_xticks(range(len(order)))
    ax.set_xticklabels(['stationary'] + [f"{g}\n{lanes.loc[lanes['pass'] == g, 'direction'].iloc[0]}" for g in order[1:]])
    ax.set_ylabel('vertical accel band power 1–20 Hz\n((m/s²)², log scale)')
    ax.set_title('IMU vibration per 2 s window; bar = median')
    fig.savefig(os.path.join(out, 'fig3_vibration_by_pass.png'))
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 4.5))
    for g in order:
        if spectra.get(g) is not None:
            ax.semilogy(f, spectra[g], color=C.get(g, C['other']), label='stationary' if g == 'still' else g)
    ax.axvspan(BAND[0], BAND[1], color='#e6e5e0', alpha=0.5, lw=0)
    ax.set_xlim(0, 25)
    ax.set_xlabel('frequency (Hz)  (Nyquist = 25 Hz for the 50 Hz IMU; shaded = 1–20 Hz label band)')
    ax.set_ylabel('PSD of vertical accel ((m/s²)²/Hz)')
    ax.set_title('Mean vibration spectrum: stationary vs each lane pass')
    ax.legend()
    fig.savefig(os.path.join(out, 'fig4_vibration_spectrum.png'))
    plt.close(fig)

    # camera snapshots at the start/end of each lane pass (video is frame-indexed at 30 fps)
    fr_path = os.path.join(a.clean, 'media', 'd435_color_frames.csv.gz')
    mp4 = os.path.join(a.clean, 'media', 'd435_color.mp4')
    if os.path.exists(fr_path) and os.path.exists(mp4):
        import subprocess
        fr = pd.read_csv(fr_path)
        os.makedirs(os.path.join(out, 'frames'), exist_ok=True)
        for _, r in lanes.iterrows():
            for tag, tt in (('start', r.t_start), ('end', r.t_end)):
                k = int(fr.frame.iloc[(fr.t - tt).abs().idxmin()])
                subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-ss', f'{k / 30.0:.3f}',
                                '-i', mp4, '-frames:v', '1', os.path.join(out, 'frames', f"{r['pass']}_{tag}.jpg")])
    lanes.to_csv(os.path.join(out, 'lane_passes.csv'), index=False)
    summary = dict(
        band_hz=BAND, imu_rate_hz=FS, window_s=WIN / FS, lanes=lanes.to_dict('records'),
        vibration=stats.to_dict('records'), still_intervals_utc=[
            [pd.to_datetime(s, unit='s', utc=True).isoformat(), pd.to_datetime(e, unit='s', utc=True).isoformat()]
            for s, e in still_ivals],
        battery_v_start=float(bms.voltage.iloc[0]), battery_v_end=float(bms.voltage.iloc[-1]),
        gnss_fixes=int(len(gga)), gnss_quality_values=sorted(gga.quality.unique().tolist()),
        gnss_hdop_median=float(gga.hdop.median()), gnss_sats_median=float(gga.sats.median()))
    json.dump(summary, open(os.path.join(out, 'summary.json'), 'w'), indent=2, default=str)
    print(lanes.drop(columns=['t_start', 't_end']).to_string())
    print(stats.to_string())


if __name__ == '__main__':
    main()

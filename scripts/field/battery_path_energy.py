#!/usr/bin/env python3
"""Battery readings and battery energy per driven PATH on the REAL Jackal (paper Mp, eq. 4, summed over a path).
Light (numpy + matplotlib), read-only on the session tables.

Path = one continuous drive in a recording: wheel-odometry speed > 0.05 m/s, gaps < 2 s merged, length >= 10 m.
Per path, from platform/mcu/status/power (battery V and total current, 1 Hz, linearly interpolated):
  E_batt_J       = integral V*I dt over the path (paper Mp, summed over the whole path)
  E_drive_J      = E_batt_J - P_idle * T  (P_idle = median battery power while the robot stood still >= 10 s)
  J/m, mean power, and the motor-driver energy integral V*(I_left+I_right) dt (50 Hz) as an independent check.
Surface mix per path: share of the path's dataset patches per terrain (datasets/20261011_prior_map_v5).
Writes results/20261012_battery_energy/{PATHS.md, paths.csv, battery_paths.png}.
"""
import csv
import gzip
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]; F = ROOT / 'datasets/field'; OUT = ROOT / 'results/20261012_battery_energy'
REC = {'s1': F / '20260926_jackal_outdoor_s1/clean_v1/tables',
       's2': F / '20261004_jackal_outdoor_s2/20261004T215917Z_j100_0751_s2_grass_gravel_clean_v1/tables',
       's3r1': F / '20261007_jackal_outdoor_s3/20261007T212358Z_j100_0751_s3_clean_v1/tables',
       's3r2': F / '20261007_jackal_outdoor_s3/20261007T220054Z_j100_0751_s3_clean_v1/tables'}
DAY = {'s1': '26 Sep', 's2': '4 Oct', 's3r1': '7 Oct R1', 's3r2': '7 Oct R2'}


def load(p, cols):
    with gzip.open(p, 'rt') as fh:
        head = fh.readline().strip().split(','); idx = [head.index(c) for c in cols]; rows = []
        for line in fh:
            v = line.rstrip('\n').split(',')
            try:
                rows.append([float(v[i]) for i in idx])
            except (ValueError, IndexError):
                continue
    a = np.array(rows, float); o = np.argsort(a[:, 0]); a = a[o]; return {c: a[:, k] for k, c in enumerate(cols)}


def integ(t, p, a, b):
    g = np.linspace(a, b, max(int((b - a) * 20), 2)); return float(np.trapz(np.interp(g, t, p), g))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    ds = json.load(open(ROOT / 'datasets/20261011_prior_map_v5/dataset.json'))['samples']
    rows, traces = [], {}
    for rec, T in REC.items():
        od = load(T / 'platform__odom.csv.gz', ['t', 'x', 'y', 'vx'])
        pw = load(T / 'platform__mcu__status__power.csv.gz', ['t', 'measured_voltages.0', 'measured_currents.0'])
        fb = load(T / 'platform__motors__feedback.csv.gz', ['t', 'drivers.0.current', 'drivers.1.current'])
        bms = load(T / 'platform__bms__state.csv.gz', ['t', 'voltage', 'percentage'])
        V, I = pw['measured_voltages.0'], pw['measured_currents.0']; P = V * I
        Pm = np.interp(fb['t'], pw['t'], V) * (fb['drivers.0.current'] + fb['drivers.1.current'])
        mv = np.abs(od['vx']) > 0.05
        # idle: battery samples where the robot had not moved for >= 10 s around them
        still = np.array([not mv[(od['t'] >= t - 5) & (od['t'] <= t + 5)].any() for t in pw['t']])
        P_idle = float(np.median(P[still])) if still.sum() > 10 else float('nan')
        # paths
        t, i, n, paths = od['t'], 0, len(od['t']), []
        while i < n:
            if not mv[i]:
                i += 1; continue
            j = i
            while j + 1 < n and (mv[j + 1] or (t[j + 1] - t[j] < 2 and np.any(mv[j + 1:j + 100]))):
                j += 1
            L = float(np.hypot(np.diff(od['x'][i:j + 1]), np.diff(od['y'][i:j + 1])).sum())
            if L >= 10:
                paths.append((t[i], t[j], L))
            i = j + 1
        S = [s for s in ds if s['recording'] == rec]
        st = {}
        lab_csv = {'s1': 'results/20261011_independent_sites/labels/s1_patch_1p5m.csv', 's2': 'results/20261011_independent_sites/labels/s2_patch_1p5m.csv',
                   's3r1': 'results/20261008_jackal_s3_drone_patches/labels_smooth05/s3r1_patch_1p5m.csv',
                   's3r2': 'results/20261008_jackal_s3_drone_patches/labels_smooth05/s3r2_patch_1p5m.csv'}[rec]
        for r in csv.DictReader(open(ROOT / lab_csv)):
            st[f"{r['session']}_{r['run']}_{int(r['unit']):05d}"] = (float(r['t_start']) + float(r['t_end'])) / 2
        for k, (a, b, L) in enumerate(paths):
            E = integ(pw['t'], P, a, b); dur = b - a
            ter = [s['terrain'] for s in S if s['patch_id'] in st and a <= st[s['patch_id']] <= b]
            mix = {x: ter.count(x) / len(ter) for x in sorted(set(ter))} if ter else {}
            rows.append(dict(recording=rec, day=DAY[rec], path=f'{rec}_p{k:02d}', t_start=round(a, 1), duration_s=round(dur, 1), length_m=round(L, 1),
                             speed_mps=round(L / dur, 3), E_batt_J=round(E, 0), E_drive_J=round(E - P_idle * dur, 0), P_idle_W=round(P_idle, 1),
                             P_mean_W=round(E / dur, 1), J_per_m=round(E / L, 1), drive_J_per_m=round((E - P_idle * dur) / L, 1),
                             E_motor_J=round(integ(fb['t'], Pm, a, b), 0), motor_J_per_m=round(integ(fb['t'], Pm, a, b) / L, 1),
                             main_surface=max(mix, key=mix.get) if mix else 'no patches', surface_mix=' '.join(f'{x}:{v:.0%}' for x, v in mix.items()),
                             n_battery_samples=int(((pw['t'] >= a) & (pw['t'] <= b)).sum())))
        traces[rec] = dict(pw=pw, P=P, bms=bms, paths=paths, P_idle=P_idle)
    with open(OUT / 'paths.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    # figure
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(len(REC) + 1, 1, figsize=(12, 3 * len(REC) + 4), constrained_layout=True)
    for a_, (rec, tr) in zip(ax, traces.items()):
        t0 = tr['pw']['t'][0]; tm = (tr['pw']['t'] - t0) / 60
        a_.plot(tm, tr['P'], lw=0.8, color='#2a6fdb', label='battery power V·I (W)')
        for (a, b, L) in tr['paths']:
            a_.axvspan((a - t0) / 60, (b - t0) / 60, color='#f2a33a', alpha=0.25)
        a_.axhline(tr['P_idle'], color='#555', ls='--', lw=1, label=f"idle {tr['P_idle']:.0f} W")
        a2 = a_.twinx(); a2.plot((tr['bms']['t'] - t0) / 60, tr['bms']['voltage'], color='#c0392b', lw=1, label='battery voltage (V)'); a2.set_ylabel('V', color='#c0392b')
        a_.set_title(f"{rec} ({DAY[rec]}): battery power; orange = driven paths; BMS {100 * tr['bms']['percentage'][0]:.0f}% → {100 * tr['bms']['percentage'][-1]:.0f}%")
        a_.set_ylabel('W'); a_.set_xlabel('minutes'); a_.legend(loc='upper left', fontsize=8)
    pr = [r for r in rows if r['main_surface'] != 'no patches' or True]
    col = {'asphalt': '#7f8c8d', 'grass': '#27ae60', 'gravel_packed': '#d35400', 'gravel_loose': '#e67e22', 'concrete': '#95a5a6', 'transition': '#8e44ad', 'no patches': '#cccccc'}
    ax[-1].bar(range(len(pr)), [r['drive_J_per_m'] for r in pr], color=[col.get(r['main_surface'], '#34495e') for r in pr])
    ax[-1].set_xticks(range(len(pr))); ax[-1].set_xticklabels([r['path'] for r in pr], rotation=70, fontsize=7)
    ax[-1].set_ylabel('driving energy J/m (idle removed)'); ax[-1].set_title('Battery energy per metre for each driven path (colour = main surface)')
    from matplotlib.patches import Patch
    ax[-1].legend(handles=[Patch(color=c, label=k) for k, c in col.items() if any(r['main_surface'] == k for r in pr)], fontsize=8)
    fig.savefig(OUT / 'battery_paths.png', dpi=110)
    L = ['# Battery energy per driven path — REAL Jackal (paper Mp summed over a path)', '',
         'Script: `scripts/field/battery_path_energy.py`. Battery V and I from `platform/mcu/status/power` (1 Hz). Figure: `battery_paths.png`.', '',
         '| path | day | length m | time s | speed m/s | battery energy kJ | idle W | mean W | J/m total | J/m driving | motor J/m (check) | main surface | mix |',
         '|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for r in rows:
        L.append(f"| {r['path']} | {r['day']} | {r['length_m']:.0f} | {r['duration_s']:.0f} | {r['speed_mps']:.2f} | {r['E_batt_J'] / 1000:.1f} | {r['P_idle_W']:.0f} | {r['P_mean_W']:.0f} | "
                 f"{r['J_per_m']:.0f} | {r['drive_J_per_m']:.0f} | {r['motor_J_per_m']:.0f} | {r['main_surface']} | {r['surface_mix']} |")
    e_b = np.array([r['E_drive_J'] for r in rows]); e_m = np.array([r['E_motor_J'] for r in rows])
    L += ['', f"Battery driving energy vs motor energy over all {len(rows)} paths: Pearson r = {np.corrcoef(e_b, e_m)[0, 1]:.3f}; "
          f"ratio (sum) = {e_b.sum() / e_m.sum():.2f}.", '',
          'Caution: the battery power is logged once per second, and the absolute battery scale is not validated',
          '(`results/20261011_energy_audit/`: integrated current is 2.1–3.4× the BMS charge drop). Comparisons between paths are supported.']
    (OUT / 'PATHS.md').write_text('\n'.join(L) + '\n'); print('\n'.join(L))


if __name__ == '__main__':
    main()

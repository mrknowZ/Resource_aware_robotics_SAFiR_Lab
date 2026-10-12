#!/usr/bin/env python3
"""Label sheet (Excel) and per-surface graphs of Mz, Mω, Mp for every 1.5 m patch of the REAL Jackal sessions.

Sources: the patch label CSVs of s1, s2 (results/20261011_independent_sites/labels/) and s3 R1/R2
(results/20261008_jackal_s3_drone_patches/labels_smooth05/), made by scripts/field/build_trajectory_labels.py
(smoothed as the paper, Gaussian sigma 0.5 patch; raw values in the *_raw columns of the CSVs).
  Mz  = ln(1 + 1–20 Hz band power of the vertical acceleration), imu_0/data_raw 50 Hz          (no unit)
  Mω  = mean of sqrt(roll rate² + pitch rate²), imu_0/data_raw gyro                              (rad/s)
  Mp  = battery energy over the patch window, ∫ V·I dt, platform/mcu/status/power, 1 Hz          (J per 1.5 m)  [paper eq. 4]
  motor energy = ∫ V_batt · (I_left + I_right) dt, platform/motors/feedback, 50 Hz                (J per 1.5 m)
Surface: the eye-verified terrain of the drone/prior-map dataset (datasets/20261011_prior_map_v5) when the patch is in
it; else asphalt for s1 passes and grass for s2 passes (one surface per session); else empty. steady = in v6_steady.
Writes results/20261012_SAFIR_dataset/labels/{labels_Mz_Momega_Mp.xlsx, labels_all.csv, by_surface.png, along_track_s3r1.png}
and links the sheet into datasets/20261012_SAFIR_dataset/labels/.
"""
import csv
import json
import os
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT / 'results/20261012_SAFIR_dataset/labels'
LAB = {'s1': 'results/20261011_independent_sites/labels/s1_patch_1p5m.csv', 's2': 'results/20261011_independent_sites/labels/s2_patch_1p5m.csv',
       's3r1': 'results/20261008_jackal_s3_drone_patches/labels_smooth05/s3r1_patch_1p5m.csv', 's3r2': 'results/20261008_jackal_s3_drone_patches/labels_smooth05/s3r2_patch_1p5m.csv'}
COLS = ['recording', 'patch_id', 'run', 'kind', 'surface', 'in_drone_dataset', 'steady', 't_start', 't_end', 'T_s', 'x', 'y', 'yaw', 'v_wheel', 'v_ref',
        'Mz', 'Momega', 'Mp_batt_J', 'E_motor_J', 'E_batt_drive_J', 'Mz_raw', 'Momega_raw', 'Mp_batt_J_raw', 'pitch_mean_deg', 'flag_slow', 'flag_turning']
SURF_ORDER = ['asphalt', 'concrete', 'grass', 'gravel_packed', 'gravel_loose', 'transition']
COL = {'asphalt': '#5f6b73', 'concrete': '#9aa5ad', 'grass': '#3b9a4a', 'gravel_packed': '#c8792b', 'gravel_loose': '#e8b07a', 'transition': '#8b6fb3'}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    v5 = {s['patch_id']: s for s in json.load(open(ROOT / 'datasets/20261011_prior_map_v5/dataset.json'))['samples']}
    v6 = {s['patch_id'] for s in json.load(open(ROOT / 'datasets/20261011_prior_map_v6_steady/dataset.json'))['samples']}
    rows = []
    for rec, p in LAB.items():
        for r in csv.DictReader(open(ROOT / p)):
            pid = f"{r['session']}_{r['run']}_{int(r['unit']):05d}"
            sur = v5[pid]['terrain'] if pid in v5 else ({'s1': 'asphalt', 's2': 'grass'}.get(rec, '') if r['kind'] == 'pass' else '')
            rows.append(dict(recording=rec, patch_id=pid, run=r['run'], kind=r['kind'], surface=sur, in_drone_dataset=int(pid in v5), steady=int(pid in v6),
                             t_start=float(r['t_start']), t_end=float(r['t_end']), T_s=float(r['T_s']), x=float(r['x']), y=float(r['y']), yaw=float(r['yaw']),
                             v_wheel=float(r['v_wheel']), v_ref=float(r['v_ref']) if r.get('v_ref') else None, Mz=float(r['Mz']), Momega=float(r['Momega']),
                             Mp_batt_J=float(r['E_batt_J']), E_motor_J=float(r['E_motor_J']), E_batt_drive_J=float(r['E_batt_drive_J']),
                             Mz_raw=float(r['Mz_raw']), Momega_raw=float(r['Momega_raw']), Mp_batt_J_raw=float(r['E_batt_J_raw']),
                             pitch_mean_deg=float(r['pitch_mean_deg']), flag_slow=int(r['flag_slow']), flag_turning=int(r['flag_turning'])))
    with open(OUT / 'labels_all.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=COLS); w.writeheader(); w.writerows(rows)
    # ---- summary per surface (patches with a surface that are in the drone dataset = eye-verified place)
    def stats(v):
        v = np.asarray(v, float); return (len(v), np.median(v), np.percentile(v, 25), np.percentile(v, 75)) if len(v) else (0, np.nan, np.nan, np.nan)
    summ = []
    for rec_set, name in ((('s1', 's2', 's3r1', 's3r2'), 'all sessions'), (('s3r1', 's3r2'), 'session 3 only')):
        for sur in SURF_ORDER:
            for only_steady in (0, 1):
                q = [r for r in rows if r['recording'] in rec_set and r['surface'] == sur and r['in_drone_dataset'] and (r['steady'] or not only_steady)]
                if not q:
                    continue
                row = dict(sessions=name, surface=sur, patches='steady only' if only_steady else 'all')
                for k in ('Mz', 'Momega', 'Mp_batt_J', 'E_motor_J'):
                    n, med, lo, hi = stats([r[k] for r in q]); row.update({'n': n, f'{k}_median': med, f'{k}_p25': lo, f'{k}_p75': hi})
                summ.append(row)
    # ---- Excel
    from openpyxl import Workbook
    from openpyxl.styles import Font
    wb = Workbook(); ws = wb.active; ws.title = 'README'
    for line in (['Jackal j100_0751 patch labels (1.5 m patch every 0.3 m), REAL data, made by scripts/field/label_sheet.py'],
                 ['Mz', 'ln(1 + 1–20 Hz band power of vertical acceleration); IMU 50 Hz; no unit'],
                 ['Momega', 'mean roll/pitch-rate norm, rad/s'], ['Mp_batt_J', 'paper Mp: battery V·I integrated over the patch, J per 1.5 m (battery logged at 1 Hz: coarse per patch)'],
                 ['E_motor_J', 'motor energy V_batt·(I_left+I_right), 50 Hz, J per 1.5 m (NOT the paper Mp)'],
                 ['E_batt_drive_J', 'Mp minus idle power × time'], ['*_raw', 'before the paper Gaussian smoothing (sigma 0.5 patch)'],
                 ['surface', 'eye-verified terrain (drone dataset v5); s1 = asphalt, s2 = grass passes; empty = not assigned'],
                 ['steady', '1 = steady driving window (no speed change, acceleration, turning, joystick change)'],
                 ['in_drone_dataset', '1 = patch is in datasets/20261011_prior_map_v5 (verified place)'],
                 ['Sheets', 'all patches · one sheet per recording · by_surface (median and quartiles)']):
        ws.append(line)
    ws['A1'].font = Font(bold=True)
    def sheet(title, data, cols):
        s = wb.create_sheet(title); s.append(cols)
        for c in s[1]:
            c.font = Font(bold=True)
        for r in data:
            s.append([r.get(c) for c in cols])
        s.freeze_panes = 'A2'
    sheet('all patches', rows, COLS)
    for rec in LAB:
        sheet(rec, [r for r in rows if r['recording'] == rec], COLS)
    sheet('by_surface', summ, list(summ[0]))
    wb.save(OUT / 'labels_Mz_Momega_Mp.xlsx')
    # ---- graphs per surface
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    q = [r for r in rows if r['in_drone_dataset'] and r['surface'] in SURF_ORDER]
    fig, ax = plt.subplots(2, 2, figsize=(16, 11), constrained_layout=True)
    for a_, (k, lab) in zip(ax.ravel(), (('Mz', 'Vibration Mz (no unit)'), ('Momega', 'Bumpiness Mω (rad/s)'), ('Mp_batt_J', 'Mp: battery energy (J per 1.5 m, 1 Hz battery)'), ('E_motor_J', 'Motor energy (J per 1.5 m, 50 Hz)'))):
        data = [[r[k] for r in q if r['surface'] == s] for s in SURF_ORDER]
        bp = a_.boxplot(data, patch_artist=True, showfliers=False, widths=0.6)
        for patch, s in zip(bp['boxes'], SURF_ORDER):
            patch.set_facecolor(COL[s]); patch.set_alpha(0.8)
        for i, (d, s) in enumerate(zip(data, SURF_ORDER)):
            xs = np.random.default_rng(0).normal(i + 1, 0.06, len(d)); a_.scatter(xs, d, s=3, color='k', alpha=0.15)
        a_.set_xticks(range(1, len(SURF_ORDER) + 1)); a_.set_xticklabels([f'{s}\nn={len(d)}' for s, d in zip(SURF_ORDER, data)])
        a_.set_title(lab); a_.grid(axis='y', alpha=0.3)
    fig.suptitle('Jackal labels per surface — all sessions, verified patches (box = middle half, line = median)', fontsize=14)
    fig.savefig(OUT / 'by_surface.png', dpi=90); plt.close(fig)
    q = sorted([r for r in rows if r['recording'] == 's3r1' and r['in_drone_dataset']], key=lambda r: r['t_start'])
    t0 = q[0]['t_start']; fig, ax = plt.subplots(3, 1, figsize=(16, 11), sharex=True, constrained_layout=True)
    for a_, (k, lab) in zip(ax, (('Mz', 'Mz'), ('Momega', 'Mω (rad/s)'), ('Mp_batt_J', 'Mp (J per 1.5 m)'))):
        for s in SURF_ORDER:
            z = [r for r in q if r['surface'] == s]
            a_.scatter([(r['t_start'] - t0) / 60 for r in z], [r[k] for r in z], s=6, color=COL[s], label=s)
        a_.set_ylabel(lab); a_.grid(alpha=0.3)
    ax[0].legend(ncol=6, fontsize=9); ax[-1].set_xlabel('minutes into session 3 run 1'); fig.suptitle('Session 3 run 1: labels along the drive, coloured by surface')
    fig.savefig(OUT / 'along_track_s3r1.png', dpi=90); plt.close(fig)
    dl = ROOT / 'datasets/20261012_SAFIR_dataset/labels'; dl.mkdir(parents=True, exist_ok=True)
    for f in ('labels_Mz_Momega_Mp.xlsx', 'labels_all.csv', 'by_surface.png', 'along_track_s3r1.png'):
        if (dl / f).exists():
            (dl / f).unlink()
        os.link(OUT / f, dl / f)
    print(f'{len(rows)} patches; summary rows {len(summ)}')
    for r in summ:
        if r['sessions'] == 'all sessions' and r['patches'] == 'all':
            print(f"{r['surface']:14s} n={r['n']:4d}  Mz {r['Mz_median']:.3f}  Mω {r['Momega_median']:.4f}  Mp {r['Mp_batt_J_median']:.0f} J  motor {r['E_motor_J_median']:.0f} J")


if __name__ == '__main__':
    main()

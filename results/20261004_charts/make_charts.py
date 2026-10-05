#!/usr/bin/env python3
"""Presentation charts for the week 2026-09-29..10-04, made ONLY from saved result files (paths in each chart's
caption list in README.md). Simulation charts -> sim/, real-Jackal charts -> real/.
Run from the repo root with .venv-terrain: .venv-terrain/bin/python results/20261004_charts/make_charts.py"""
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

OUT = Path('results/20261004_charts'); (OUT / 'sim').mkdir(parents=True, exist_ok=True); (OUT / 'real').mkdir(exist_ok=True)
P = Path('results/20261002_paper_completion')
plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False, 'figure.dpi': 130})
C_STRAIGHT, C_PLAN, C_DRONE, C_FRONT = '#c0392b', '#2e86c1', '#1f618d', '#ca6f1e'
MODELS = [('resnet18', 'ResNet18'), ('dinov2', 'DINOv2'), ('dinov3', 'DINOv3')]
J = lambda p: json.load(open(p))


def save(fig, name, note):
    fig.text(0.01, -0.03, note, fontsize=7, color='grey', ha='left', va='top', wrap=True)
    fig.savefig(OUT / name, bbox_inches='tight'); plt.close(fig); print('wrote', OUT / name)


# ---------- S1: cost-map paths vs straight, every location (paper Fig. 5) ----------
def drives(path, key):
    d = J(path)['drives']
    return [(x.get('path_name') or '', x['capture'], x[key]) for x in d]

sets = []
for loc, f in (('Region A\n(held-out track)', 'results/20260930_costmap_drive_test/analysis_final/drive_test_summary.json'),
               ('Location C', 'results/20261002_second_location/drive_test_analysis/drive_test_summary.json'),
               ('Location D', 'results/20261002_third_location/drive_test_analysis/drive_test_summary.json')):
    D = drives(f, 'measured_Mz_x_m')
    sets.append((loc, [v for p, _, v in D if p == 'straight'], [v for p, _, v in D if p == 'planned']))
E = drives(P / 'e4_fig5/drive_test_analysis/drive_test_summary.json', 'measured_Mz_x_m')
sets.append(('Field E\n(unseen field)', [v for _, c, v in E if '_e4_base' in c], [v for _, c, v in E if '_e4_Mz' in c]))
fig, ax = plt.subplots(figsize=(8.5, 4.2)); x = np.arange(len(sets)); w = 0.36
for i, (loc, s, p) in enumerate(sets):
    ax.bar(i - w / 2, np.mean(s), w, color=C_STRAIGHT, label='straight path' if i == 0 else None)
    ax.bar(i + w / 2, np.mean(p), w, color=C_PLAN, label='path planned on the drone cost map' if i == 0 else None)
    ax.scatter([i - w / 2] * len(s), s, color='k', s=10, zorder=3); ax.scatter([i + w / 2] * len(p), p, color='k', s=10, zorder=3)
    red = 100 * (1 - np.mean(p) / np.mean(s))
    ax.text(i + w / 2, np.mean(p) + 1.0, f'−{red:.1f} %' if red > 99 else f'−{red:.0f} %', ha='center', fontweight='bold', color=C_PLAN)
ax.set_xticks(x); ax.set_xticklabels([s[0] for s in sets]); ax.set_ylabel('measured vibration along the drive (Mz × m)')
ax.set_title('Simulation: paths planned on drone cost maps avoid rough ground (paper Fig. 5)'); ax.legend(frameon=False)
save(fig, 'sim/S1_costmap_paths_vs_straight.png', 'Bars = mean of 3 drives (dots = each drive). Sources: 20260930_costmap_drive_test, 20261002_second_location, 20261002_third_location, 20261002_paper_completion/e4_fig5.')


# ---------- S2: drone vs front camera (paper Table I), three camera conditions ----------
conds = [('Body-fixed drone camera', P / 'e1_table1/ACD_r7_p15', P / 'e1_strict/ACD_r7_lolo'),
         ('Tilt-corrected afterwards', P / 'e1_table1/ACD_r7_tiltreg_p15', P / 'e1_strict/ACD_r7_tiltreg_lolo'),
         ('Stabilised camera (gimbal)', Path('results/20261003_gimbal_experiment/e1_P'), Path('results/20261003_gimbal_experiment/e1_S'))]
fig, axs = plt.subplots(1, 2, figsize=(11, 4.6), sharey=True)
for ax, metric, title in zip(axs, ('Mz', 'Momega'), ('Vibration Mz', 'Bumpiness Mω')):
    for ci, (cname, pdir, sdir) in enumerate(conds):
        for pi, (proto, d) in enumerate((('paper split', pdir), ('new location', sdir))):
            t = J(d / 'table1/table1.json')['metrics'][metric]['models']
            for mi, (m, mname) in enumerate(MODELS):
                row = t[m]['whole']; y = -(ci * 4.0 + 0.6 + pi * 1.6 + mi * 0.42)
                col = C_DRONE if row['paper_pct_ci'][0] > 0 else (C_FRONT if row['paper_pct_ci'][1] < 0 else 'grey')
                ax.errorbar(row['paper_pct'], y, xerr=[[row['paper_pct'] - row['paper_pct_ci'][0]], [row['paper_pct_ci'][1] - row['paper_pct']]],
                            fmt='o', color=col, ms=4, capsize=2)
                if ax is axs[0]:
                    ax.text(-108, y, f'{mname} · {proto}', va='center', fontsize=7)
        ax.axhspan(-(ci * 4.0 + 3.5), -(ci * 4.0 - 0.2), color='0.94' if ci % 2 == 0 else 'white', zorder=0)
        ax.text(-108 if ax is axs[0] else -58, -(ci * 4.0 + 0.1), f'{ci + 1}. {cname}', va='center', fontsize=8.5, fontweight='bold')
    ax.axvline(0, color='k', lw=0.8); ax.set_xlim(-110 if ax is axs[0] else -60, 45); ax.set_title(title); ax.set_yticks([])
    ax.set_xlabel('← front camera better      drone better → (% of error)')
fig.suptitle('Simulation: drone vs robot front camera (paper Table I) — the drone wins once its camera is stabilised')
save(fig, 'sim/S2_table1_drone_vs_front.png', 'Dots = 100·(error_front − error_drone)/error_front, 95 % CI (bootstrap by drive). Blue = drone reliably better, orange = front reliably better, grey = no reliable difference. Paper split = 5-fold; new location = train on 2 locations, test on the 3rd.')


# ---------- S3: drone image registration error before/after the gimbal ----------
g = J('results/20261003_gimbal_experiment/registration/g2_registration.json')
locs = ['A', 'C', 'D']
before = [g[l]['2026-10-02 uncorrected']['level_plane']['p95'] for l in locs]
after = [g[l]['E5 gimbal']['level_plane']['p95'] for l in locs]
fig, ax = plt.subplots(figsize=(6.5, 3.8)); x = np.arange(3)
ax.bar(x - 0.2, before, 0.4, color=C_FRONT, label='body-fixed camera'); ax.bar(x + 0.2, after, 0.4, color=C_DRONE, label='stabilised camera (gimbal)')
for i in range(3):
    ax.text(i - 0.2, before[i] + 0.05, f'{before[i]:.2f}', ha='center', fontsize=8); ax.text(i + 0.2, after[i] + 0.05, f'{after[i]:.2f}', ha='center', fontsize=8)
ax.set_xticks(x); ax.set_xticklabels([f'Location {l}' for l in locs]); ax.set_ylabel('95th-percentile error (m)')
ax.set_title('Simulation: where drone patches land vs the robot (independent bumper check)'); ax.legend(frameon=False, loc='upper left', bbox_to_anchor=(1.0, 1.0))
save(fig, 'sim/S3_gimbal_registration_error.png', 'Source: results/20261003_gimbal_experiment/registration/g2_registration.json (level projection, all frames).')


# ---------- S4: front-camera error vs distance ahead (paper Fig. 3) ----------
fig, axs = plt.subplots(1, 2, figsize=(10, 3.8), sharey=False)
for ax, metric in zip(axs, ('Mz', 'Momega')):
    d = J(P / f'e2_distance/regionA_p15/front_{metric}/report/distance_report.json')
    for (m, mname), col in zip(MODELS, ('#1b4f72', '#117a65', '#7d3c98')):
        b = d['models'][m]['bins']; xc = [np.mean(bb['bin_m']) for bb in b]
        y = [bb['minus_uav'] for bb in b]; lo = [bb['minus_uav_ci'][0] for bb in b]; hi = [bb['minus_uav_ci'][1] for bb in b]
        ax.plot(xc, y, 'o-', color=col, label=mname, ms=3); ax.fill_between(xc, lo, hi, color=col, alpha=0.15)
    ax.axhline(0, color='k', lw=0.8); ax.set_xlabel('distance of the patch ahead of the front camera (m)')
    ax.set_ylabel('front error − drone error (RMSE)'); ax.set_title(f'{metric}: above 0 = drone better')
axs[0].legend(frameon=False)
fig.suptitle('Simulation: the front camera loses accuracy with distance (paper Fig. 3; Region A, body-fixed drone)')
save(fig, 'sim/S4_front_camera_vs_distance.png', 'Source: results/20261002_paper_completion/e2_distance/regionA_p15/front_*/report/distance_report.json (95 % CI band).')


# ---------- S5: blur (paper Fig. 4) ----------
fig, ax = plt.subplots(figsize=(6.5, 3.8))
for name, f, col in (('body-fixed drone images', P / 'e3_blur/regionA_p15/blur_report.json', C_FRONT),
                     ('tilt-corrected drone images', P / 'e3_blur/regionA_p15_tiltreg/blur_report.json', C_DRONE)):
    r = J(f)['models']['resnet18']; dd = [x['d_m'] for x in r]
    ax.plot(dd, [x['minus_d0'] for x in r], 'o-', color=col, label=name, ms=3)
    ax.fill_between(dd, [x['minus_d0_ci'][0] for x in r], [x['minus_d0_ci'][1] for x in r], color=col, alpha=0.15)
ax.axhline(0, color='k', lw=0.8); ax.set_xlabel('simulated extra blur (equivalent distance d, m)'); ax.set_ylabel('error change vs no blur (RMSE)')
ax.set_title('Simulation: blur HELPS the drone model (paper: it hurts) — open question'); ax.legend(frameon=False)
save(fig, 'sim/S5_blur_effect.png', 'ResNet18, Mz, Region A. Below 0 = blur lowers the error. Source: results/20261002_paper_completion/e3_blur/regionA_p15[_tiltreg]/blur_report.json.')


# ---------- S6: power stand-in Mp_sim ----------
p = J(P / 'mp_sim/S/prior_baseline.json')['evals']
ev = p[str(P / 'e1_strict/ACD_r7_lolo/drone_Mp_sim')]['rows']
labels = ['constant\n(guess the mean)', 'previous 5 s of\nthrottle only'] + [f'{n}\n(drone images)' for _, n in MODELS]
vals = [ev['resnet18']['whole']['rmse_const'], ev['resnet18']['whole']['rmse_prior']] + [ev[m]['whole']['rmse_model'] for m, _ in MODELS]
fig, ax = plt.subplots(figsize=(7, 3.8))
ax.bar(range(5), vals, color=['0.6', '#27ae60', C_DRONE, C_DRONE, C_DRONE])
for i, v in enumerate(vals):
    ax.text(i, v + 0.01, f'{v:.3f}', ha='center', fontsize=8)
ax.set_xticks(range(5)); ax.set_xticklabels(labels, fontsize=8); ax.set_ylabel('error on an unseen location (RMSE)')
ax.set_title('Simulation: the power stand-in follows the speed controller, not the terrain')
save(fig, 'sim/S6_power_proxy_vs_throttle.png', 'Lower is better. Mp_sim = commanded throttle × speed (not measured power). Source: results/20261002_paper_completion/mp_sim/S/prior_baseline.json.')


# ---------- Real Jackal ----------
R = Path('results/20261004_jackal_s1_s2_labels')
def seg(session):
    rows = [r for r in csv.DictReader(open(R / f'{session}_segment_2p5m.csv')) if r['kind'] == 'pass']
    return [r for r in rows if not (int(r['flag_slow']) or int(r['flag_turning']) or int(r['flag_short']))]
A, G = seg('s1_asphalt'), seg('s2_grass')
groups = [('asphalt\n(09-26)', A, '#7f8c8d'), ('grass, downhill\n"out" (10-04)', [r for r in G if r['direction'] == 'out'], '#58d68d'),
          ('grass, uphill\n"back" (10-04)', [r for r in G if r['direction'] == 'back'], '#1e8449')]

# R1: label distributions
keys = [('Mz', 'Vibration Mz (1–20 Hz)'), ('Momega', 'Bumpiness Mω (rad/s)'),
        ('E_motor_per_m', 'Motor energy (J per metre)'), ('pitch_mean_deg', 'Mean pitch (°; − = nose up)')]
fig, axs = plt.subplots(1, 4, figsize=(14, 4))
for ax, (k, t) in zip(axs, keys):
    data = [[float(r['E_motor_J']) / float(r['length_m']) if k == 'E_motor_per_m' else float(r[k]) for r in S] for _, S, _ in groups]
    b = ax.boxplot(data, patch_artist=True, widths=0.6, showfliers=False)
    for patch, (_, _, col) in zip(b['boxes'], groups):
        patch.set_facecolor(col)
    for i, dd in enumerate(data):
        ax.scatter(np.random.default_rng(i).normal(i + 1, 0.06, len(dd)), dd, s=5, color='k', alpha=0.4)
    ax.set_xticklabels([g[0] for g in groups], fontsize=7); ax.set_title(t, fontsize=9)
fig.suptitle('Real Jackal: grass vs asphalt, straight passes at ≈ 0.54 m/s (2.5 m segments)')
save(fig, 'real/R1_labels_grass_vs_asphalt.png', 'One asphalt road (session 1) and one sloped grass strip (session 2), different days. Source: results/20261004_jackal_s1_s2_labels/*_segment_2p5m.csv.')

# R2: effects with CIs (surface vs slope)
e = J(R / 'grass_vs_asphalt.json')['effects']
comp = [('surface: grass out − asphalt (all)', 'Surface effect\n(grass vs asphalt, same slope)'), ('slope: grass back − grass out', 'Slope effect\n(grass uphill vs downhill)')]
show = [('Mz', 'Mz', 1), ('Momega', 'Mω', 1), ('E_motor_J', 'motor energy\n(J per 2.5 m ÷ 100)', 100), ('E_batt_drive_J', 'battery − idle\n(J per 2.5 m ÷ 100)', 100)]
fig, ax = plt.subplots(figsize=(9, 4.2)); w = 0.35
for ci, (ck, cname) in enumerate(comp):
    for ki, (k, kl, sc) in enumerate(show):
        r = e[ck][k]['block']; x = ki + (ci - 0.5) * w
        ax.bar(x, r['diff'] / sc, w, color=['#2471a3', '#d35400'][ci], label=cname if ki == 0 else None)
        ax.errorbar(x, r['diff'] / sc, yerr=[[(r['diff'] - r['ci'][0]) / sc], [(r['ci'][1] - r['diff']) / sc]], color='k', capsize=3)
ax.axhline(0, color='k', lw=0.8); ax.set_xticks(range(len(show))); ax.set_xticklabels([s[1] for s in show], fontsize=8)
ax.set_ylabel('difference of medians'); ax.legend(frameon=False)
ax.set_title('Real Jackal: grass raises vibration AND energy; the uphill slope raises energy but not vibration')
save(fig, 'real/R2_surface_vs_slope_effects.png', '95 % CI resampling 3-segment blocks. Energies divided by 100 to share the axis. Source: results/20261004_jackal_s1_s2_labels/grass_vs_asphalt.json.')

# R3: per-pass battery power and vibration
rows = []
for sess, S, lab in (('s1_asphalt', A, 'asphalt'), ('s2_grass', G, 'grass')):
    for run in sorted({r['run'] for r in S}):
        X = [r for r in S if r['run'] == run]
        rows.append((f"{lab[0].upper()}-{run}\n{X[0]['direction']}", sum(float(r['E_batt_J']) for r in X) / sum(float(r['T_s']) for r in X),
                     np.median([float(r['Mz']) for r in X]), '#7f8c8d' if lab == 'asphalt' else ('#58d68d' if X[0]['direction'] == 'out' else '#1e8449')))
fig, axs = plt.subplots(1, 2, figsize=(12, 3.8))
for ax, j, t in ((axs[0], 1, 'Battery power while driving (W)'), (axs[1], 2, 'Median vibration Mz')):
    ax.bar(range(len(rows)), [r[j] for r in rows], color=[r[3] for r in rows])
    for i, r in enumerate(rows):
        ax.text(i, r[j] * 1.01, f'{r[j]:.0f}' if j == 1 else f'{r[j]:.2f}', ha='center', fontsize=7)
    ax.set_xticks(range(len(rows))); ax.set_xticklabels([r[0] for r in rows], fontsize=7, rotation=30, ha='right'); ax.set_title(t)
fig.suptitle('Real Jackal: every pass — A = asphalt (09-26, grey), G = grass (10-04; light = downhill, dark = uphill); idle ≈ 60–63 W included')
save(fig, 'real/R3_per_pass_power_and_vibration.png', 'Source: results/20261004_jackal_s1_s2_labels/*_segment_2p5m.csv (pass segments).')

# R4: vibration along the drive, one full pass each
fig, ax = plt.subplots(figsize=(10, 3.6))
for sess, run, lab, col in (('s1_asphalt', 'P1', 'asphalt P1', '#7f8c8d'), ('s2_grass', 'P3', 'grass P3 (downhill)', '#58d68d'),
                            ('s2_grass', 'P2', 'grass P2 (uphill)', '#1e8449')):
    X = [r for r in csv.DictReader(open(R / f'{sess}_patch_1p5m.csv')) if r['run'] == run]
    ax.plot([float(r['s0_m']) + 0.75 for r in X], [float(r['Mz']) for r in X], color=col, label=lab, lw=1.2)
ax.set_xlabel('distance along the pass (m)'); ax.set_ylabel('Mz per 1.5 m patch'); ax.legend(frameon=False)
ax.set_title('Real Jackal: vibration label along three passes (patches every 0.3 m)')
save(fig, 'real/R4_vibration_along_pass.png', 'Source: results/20261004_jackal_s1_s2_labels/*_patch_1p5m.csv.')

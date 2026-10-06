#!/usr/bin/env python3
"""Week-9 result figures (2026-10-06): model demo and held-out trajectory test. SIMULATION ONLY.

Reads only committed result files; writes PNGs next to this script.
Interpreter: .venv-terrain/bin/python (numpy, matplotlib). Run from the repository root.
"""
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap

OUT = Path(__file__).resolve().parent
DEMO = Path('results/20261006_model_demo')
TT = Path('results/20261006_trajectory_test')
PLAN = Path('results/20261006_planner_models/plan_resnet18_s0_inflate2p5')

# validated palette (dataviz reference, light mode): slot 1 blue, 2 orange; recessive greys for ink and grid
BLUE, ORANGE, GREY = '#2a78d6', '#eb6834', '#8a8984'
SURF, INK, INK2, GRID = '#fcfcfb', '#0b0b0b', '#52514e', '#e4e3df'
plt.rcParams.update({'figure.facecolor': SURF, 'axes.facecolor': SURF, 'savefig.facecolor': SURF,
                     'axes.edgecolor': GRID, 'axes.labelcolor': INK2, 'xtick.color': INK2, 'ytick.color': INK2,
                     'text.color': INK, 'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.8,
                     'axes.spines.top': False, 'axes.spines.right': False, 'font.size': 11,
                     'axes.titlesize': 13, 'axes.titleweight': 'bold', 'axes.titlelocation': 'left'})
SEQ = LinearSegmentedColormap.from_list('seq', ['#f3f1ec', '#c9b8e8', '#7a5cc4', '#3b1f86'])  # one hue, light -> dark


def note(fig, text):
    import textwrap
    w = int(fig.get_figwidth() * 15)
    fig.text(0.01, 0.01, textwrap.fill(text, w), fontsize=8.5, color=INK2, ha='left', va='bottom')


def pose_en(cap):
    p = np.loadtxt(Path(cap) / 'Husky1/pose_world_frame.txt', usecols=(1, 2))
    return p[:, 1], p[:, 0]          # E = AirSim y, N = AirSim x


# ---------------- 1. demo: map with driven tracks + vibration along the drive ----------------
def demo():
    plan = json.loads((PLAN / 'drive_plan.json').read_text())
    z = np.load(Path(plan['costmap_dir']) / 'costmap.npz'); x0, y0, c, rows, cols = z['grid']
    summ = json.loads((DEMO / 'analysis/drive_test_summary.json').read_text())['drives']
    drv = {d['path_name']: d for d in summ}
    fig, (a, b) = plt.subplots(1, 2, figsize=(13, 7.2), gridspec_kw={'width_ratios': [1, 1.35]})
    a.grid(False)
    im = a.imshow(np.ma.masked_invalid(z['mean']), origin='lower', cmap=SEQ, vmin=0, vmax=1.6,
                  extent=[x0, x0 + cols * c, y0, y0 + rows * c])
    for name, col, lab in (('straight', ORANGE, 'Straight'), ('planned', BLUE, 'Model-planned')):
        e, n = pose_en(drv[name]['capture'])
        a.plot(e, n, color=col, lw=2.5, solid_capstyle='round', label=f"{lab} ({drv[name]['track_length_m']:.1f} m driven)")
    s, g = plan['settings']['start'], plan['settings']['goal']
    a.plot(*s, 'o', ms=10, color=INK, mec=SURF, mew=2); a.annotate('start', s, (8, -4), textcoords='offset points', color=INK)
    a.plot(*g, 's', ms=9, color=INK, mec=SURF, mew=2); a.annotate('goal', g, (8, -4), textcoords='offset points', color=INK)
    a.grid(False); a.set_xlabel('East (m)'); a.set_ylabel('North (m)'); a.set_aspect('equal')
    a.set_title('Drone cost map and driven tracks')
    a.legend(loc='upper left', fontsize=9, frameon=True, facecolor=SURF, edgecolor=GRID)
    cb = fig.colorbar(im, ax=a, fraction=0.05, pad=0.02); cb.set_label('Predicted vibration Mz (ResNet18)'); cb.outline.set_visible(False)

    for name, col, lab in (('straight', ORANGE, 'Straight'), ('planned', BLUE, 'Model-planned')):
        w = drv[name]['windows']
        mid = [(q['start_m'] + q['end_m']) / 2 for q in w]
        b.plot(mid, [q['Mz'] for q in w], '-o', color=col, lw=2, ms=8, mec=SURF, mew=2,
               label=f"{lab}: total {drv[name]['measured_Mz_x_m']:.2f} Mz·m")
        if name == 'straight':
            for q, m in zip(w, mid):
                if q['region'] in ('coarse_rock', 'fine_gravel') and q is w[[r['region'] for r in w].index(q['region'])]:
                    b.annotate(q['region'].replace('_', ' '), (m, q['Mz']), (6, 6), textcoords='offset points', color=INK2, fontsize=9)
    tot_s, tot_p = drv['straight']['measured_Mz_x_m'], drv['planned']['measured_Mz_x_m']
    b.set_xlabel('Distance along the drive (m)'); b.set_ylabel('Measured vibration Mz (3 m windows)')
    b.set_title(f'Measured vibration: {100 * (tot_p / tot_s - 1):.1f} % on the model-planned path')
    b.legend(loc='upper right', fontsize=10, frameon=False); b.set_ylim(bottom=0)
    note(fig, 'Simulation (HERCULES, simulated Husky), held-out track never seen in training, 2026-10-06. '
              'Source: results/20261006_model_demo/analysis/')
    fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(OUT / 'fig1_model_demo.png', dpi=160); plt.close(fig)


# ---------------- 2. trajectory test: image head minus each baseline (forest plot) ----------------
def forest():
    sc = json.loads((TT / 'score_primary/scores.json').read_text())['scores']
    outs = [('Mz', 'Mean vibration Mz', ''), ('Momega', 'Angular vibration', 'rad/s'), ('tilt', 'Max tilt', 'deg'),
            ('T', 'Drive time', 's'), ('dV', 'Speed loss', 'm/s')]
    names = {'const': 'constant', 'nominal': 'nominal time', 'ref': 'speed-only model'}
    fig, axs = plt.subplots(len(outs), 1, figsize=(10, 8.6), sharex=False)
    for ax, (k, lab, unit) in zip(axs, outs):
        s = sc[k]; bl = list(s['baselines'].items())
        for i, (b, v) in enumerate(bl):
            beat = v['ci'][1] < 0
            ax.plot(v['ci'], [i, i], color=BLUE if beat else GREY, lw=3, solid_capstyle='round')
            ax.plot(v['mae_img_minus_b'], i, 'o', ms=9, color=BLUE if beat else GREY, mec=SURF, mew=2)
            ax.text(1.01, i, f"vs {names[b]}: {v['mae_img_minus_b']:+.3g}", transform=ax.get_yaxis_transform(),
                    va='center', fontsize=9.5, color=INK2)
        ax.axvline(0, color=INK, lw=1)
        ax.set_yticks([]); ax.set_ylim(-0.7, len(bl) - 0.3); ax.grid(axis='y', visible=False)
        verdict = 'PASS' if s['PASS'] else 'not shown'
        ax.set_title(f"{lab}{' (' + unit + ')' if unit else ''} — {verdict}", fontsize=11.5,
                     color=INK if s['PASS'] else INK2)
        lo = min(min(v['ci'][0] for _, v in bl), 0); hi = max(max(v['ci'][1] for _, v in bl), 0)
        pad = 0.15 * (hi - lo); ax.set_xlim(lo - pad, hi + pad)
    axs[-1].set_xlabel('Image-model error minus baseline error (drive level; < 0 = image model better)')
    fig.suptitle('Held-out trajectory test: does the drone image improve pre-drive predictions?',
                 x=0.01, ha='left', fontweight='bold', fontsize=13.5)
    note(fig, 'Dot = mean difference in absolute error over 10 held-out drives; bar = 95 % bootstrap CI (by drive). '
              'Blue: CI entirely below 0 (beats that baseline). Simulation. Source: results/20261006_trajectory_test/score_primary/')
    fig.tight_layout(rect=(0, 0.05, 0.82, 0.96)); fig.savefig(OUT / 'fig2_trajectory_test_scores.png', dpi=160); plt.close(fig)


# ---------------- 3. per-drive Mz: measured vs predicted ----------------
def per_drive():
    R = [r for r in csv.DictReader(open(TT / 'score_primary/predictions.csv')) if r['output'] == 'Mz']
    fig, ax = plt.subplots(figsize=(11, 5.6))
    x = np.arange(len(R)); f = lambda r, k: float(r[k])
    for i, r in enumerate(R):
        ax.plot([i, i], sorted([f(r, 'measured'), f(r, 'img')]), color=BLUE, lw=1.2, alpha=0.5)
    ax.plot(x, [f(r, 'ref_only') for r in R], 'D', ms=8, color=ORANGE, mec=SURF, mew=2, label='Speed-only model (no image)')
    ax.plot(x, [f(r, 'img') for r in R], 'o', ms=10, color=BLUE, mec=SURF, mew=2, label='Image model (drone cost map)')
    ax.plot(x, [f(r, 'measured') for r in R], '_', ms=22, mew=3, color=INK, label='Measured after driving')
    ax.axhline(f(R[0], 'const'), color=GREY, lw=1.2, ls='--'); ax.text(len(R) - 0.5, f(R[0], 'const'), ' constant', va='bottom', ha='right', color=INK2, fontsize=9)
    stuck = {'to_H_lane_03', 'to_H_lane_04', 'to_H_curve_03'}
    ax.set_xticks(x, [r['drive'].replace('to_H_', '') + f"\nv {r['v_ref']}" + ('\nSTUCK' if r['drive'] in stuck else '') for r in R], fontsize=9)
    ax.set_ylabel('Drive mean vibration Mz'); ax.set_ylim(bottom=0)
    ax.set_title('Mean vibration per held-out drive: predicted before driving vs measured')
    ax.legend(loc='upper right', frameon=False, fontsize=10)
    note(fig, 'Image-model MAE 0.148 vs 0.272 speed-only and 0.273 constant. Most of the gain: the two obstacle routes '
              '(off the rough strips). Simulation. Source: results/20261006_trajectory_test/score_primary/predictions.csv')
    fig.tight_layout(rect=(0, 0.06, 1, 1)); fig.savefig(OUT / 'fig3_vibration_per_drive.png', dpi=160); plt.close(fig)


# ---------------- 4. geometry: area and closest-obstacle errors with tolerances ----------------
def geometry():
    rows = json.loads((TT / 'score_primary/scores.json').read_text())['scores']['geometry']['rows']
    fig, (a, b) = plt.subplots(1, 2, figsize=(13, 5.4))
    for ax, key, tol, lab, unit in ((a, 'area_err_pct', 10, 'Discovered area', '%'), (b, 'dmin_err_m', 0.75, 'Closest obstacle', 'm')):
        v = [r[key] for r in rows]; y = np.arange(len(rows))
        ax.axvspan(-tol, tol, color=BLUE, alpha=0.10, lw=0)
        ax.axvline(0, color=INK, lw=1)
        ok = [abs(e) <= tol for e in v]
        ax.barh(y, v, height=0.62, color=[BLUE if o else ORANGE for o in ok], edgecolor=SURF, linewidth=2)
        for yi, e in zip(y, v):
            ax.text(e + (0.6 if unit == '%' else 0.04) * np.sign(e), yi, f'{e:+.1f}{unit}' if unit == '%' else f'{e:+.2f} m',
                    va='center', ha='left' if e >= 0 else 'right', fontsize=9, color=INK2)
        ax.set_yticks(y, [r['drive'].replace('to_H_', '') for r in rows]); ax.invert_yaxis(); ax.grid(axis='y', visible=False)
        n_ok = sum(ok)
        ax.set_title(f"{lab}: {n_ok}/{len(rows)} within ±{tol:g} {unit}\n{'pass' if n_ok >= 8 else 'FAIL'} (needs 8 of 10)")
        ax.set_xlabel(f'Predicted − measured ({unit})')
        lim = max(abs(min(v)), abs(max(v)), tol) * 1.3; ax.set_xlim(-lim, lim)
    fig.suptitle('Geometric predictions from the drone survey (before driving) vs LiDAR', x=0.01, ha='left',
                 fontweight='bold', fontsize=13.5)
    note(fig, 'Shaded band = pre-registered tolerance. Blue = within tolerance, orange = outside. Area is under-predicted '
              '15–24 % on completed drives (cause open). Simulation. Source: results/20261006_trajectory_test/')
    fig.tight_layout(rect=(0, 0.05, 1, 0.95)); fig.savefig(OUT / 'fig4_geometry.png', dpi=160); plt.close(fig)


if __name__ == '__main__':
    demo(); forest(); per_drive(); geometry()
    print('wrote', sorted(p.name for p in OUT.glob('*.png')))

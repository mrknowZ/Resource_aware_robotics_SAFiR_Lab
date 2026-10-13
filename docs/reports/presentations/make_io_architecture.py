#!/usr/bin/env python3
"""Input -> output architecture diagram of the trajectory-cost model (professor's list, D-016), with honest status.
Status per box from docs/field/INPUTS_OUTPUTS_LAYER_BY_LAYER.md and the results it cites (2026-10-13).
Writes docs/reports/presentations/io_architecture.png (16:9, for the Week 10 slides).
Run: .venv-terrain/bin/python docs/reports/presentations/make_io_architecture.py
"""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

NAVY, INK, MUTED, GOLD = '#14213D', '#1F2A44', '#5B6478', '#B8892B'
ST = {'DONE': ('#DDF0E4', '#2E7D4F'), 'PARTIAL': ('#FCEBCB', '#A86B00'), 'LABEL ONLY': ('#E9ECF1', '#5B6478'),
      'NOT YET': ('#F6DCDC', '#A33A3A'), 'FIXED': ('#E3E9F6', '#2F4E8C')}
fig = plt.figure(figsize=(16, 9), dpi=120); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 16); ax.set_ylim(0, 9); ax.axis('off')
fig.patch.set_facecolor('white')


def box(x, y, w, h, title, lines=(), status=None, fs=12.5, face=None):
    fc, ec = ST[status] if status else (face or '#FFFFFF', NAVY)
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.02,rounding_size=0.12', fc=fc, ec=ec, lw=1.6))
    ax.text(x + 0.15, y + h - 0.16, title, ha='left', va='top', fontsize=fs, fontweight='bold', color=INK)
    if status:
        ax.text(x + w - 0.12, y + h - 0.14, status, ha='right', va='top', fontsize=9.5, fontweight='bold', color=ec,
                bbox=dict(boxstyle='round,pad=0.18', fc='white', ec=ec, lw=1))
    for i, t in enumerate(lines):
        ax.text(x + 0.15, y + h - 0.55 - 0.33 * i, t, ha='left', va='top', fontsize=10.8, color=INK)


def arrow(p, q, text=None, dashed=False, col=NAVY, rad=0.0, tx=None):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle='-|>', mutation_scale=16, lw=1.8, color=col,
                                 linestyle=(0, (5, 3)) if dashed else '-', connectionstyle=f'arc3,rad={rad}'))
    if text:
        mx, my = tx or ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        ax.text(mx, my, text, ha='center', va='center', fontsize=9.8, color=MUTED, style='italic',
                bbox=dict(boxstyle='round,pad=0.15', fc='white', ec='none'))


def lane(y, h, label, bottom=False):
    ax.add_patch(FancyBboxPatch((3.75, y), 8.35, h, boxstyle='round,pad=0.02,rounding_size=0.15', fc='#F7F8FB', ec='#D5DAE3', lw=1))
    ax.text(3.95, y + 0.1 if bottom else y + h - 0.12, label, ha='left', va='bottom' if bottom else 'top', fontsize=11,
            fontweight='bold', color=GOLD)


# column headers
for x, t in ((1.8, 'INPUTS'), (7.9, 'MODEL  +  PLANNER'), (14.05, 'OUTPUTS (per path)')):
    ax.text(x, 8.75, t, ha='center', va='center', fontsize=15, fontweight='bold', color=NAVY)

# ---------------- inputs
box(0.25, 6.55, 3.25, 1.75, '1  UAV aerial image', ['DJI drone, camera straight down', 'the ONLY input the model', 'sees when planning'], 'DONE')
box(0.25, 4.65, 3.25, 1.65, '2  Reference trajectory', ['path x: start → goal', 'speed ẋ = v_ref', 'only one speed driven (0.54 m/s)'], 'PARTIAL')
box(0.25, 3.45, 3.25, 0.95, '3  Robot: Jackal', ['j100_0751; one model per robot'], 'FIXED')
box(0.25, 0.35, 3.25, 2.85, '4  Sensors on the robot', ['IMU (accel + gyro), 50 Hz', 'wheel odometry, 50 Hz', 'motor current 50 Hz, battery 1 Hz',
                                                      'LiDAR VLP-16, 10 Hz', 'GPS, front camera D435', 'used to TEACH the model'], 'FIXED')

# ---------------- planning lane
lane(5.0, 3.45, 'PLANNING  (before the robot drives)')
box(4.0, 5.3, 2.5, 2.6, 'Image model', ['1.5 m patch → value', 'ResNet18 (paper)', 'DINOv2 / DINOv3', '+ head 384-256-64-1'], 'DONE', fs=12)
box(6.85, 5.3, 2.45, 2.6, 'Cost maps', ['vibration Mz', 'bumpiness Mω', 'motor energy', 'unknown ground', '= blocked'], 'DONE', fs=12)
box(9.6, 5.3, 2.35, 2.6, 'Planner', ['Dijkstra candidates', 'drop beaten paths', 'mission weights', '→ ONE path', 'sim: driven ✓'], 'DONE', fs=12)
arrow((3.5, 7.4), (4.0, 7.0))
arrow((6.5, 6.6), (6.85, 6.6))
arrow((9.3, 6.6), (9.6, 6.6))
arrow((3.5, 5.3), (9.6, 5.55), 'start, goal, v_ref', rad=-0.12, tx=(7.9, 5.12))

# ---------------- training lane
lane(0.25, 4.5, 'TRAINING  (labels measured after driving, every 1.5 m — no hand labels)', bottom=True)
rows = [('IMU vertical accel', 'vibration Mz', 'DONE'), ('IMU gyro (roll/pitch rate)', 'bumpiness Mω', 'DONE'),
        ('motor current × battery V', 'energy (Mp)', 'PARTIAL'), ('IMU pitch / roll (LiDAR checks sign)', 'slope, tilt → tipping', 'LABEL ONLY'),
        ('v_ref − true speed (drone track)', 'speed loss ΔV', 'NOT YET'), ('LiDAR returns', 'closest obstacle d_min, new area', 'LABEL ONLY')]
for i, (src, lab, st) in enumerate(rows):
    y = 3.75 - 0.55 * i; fc, ec = ST[st]
    ax.add_patch(FancyBboxPatch((4.0, y - 0.21), 7.95, 0.44, boxstyle='round,pad=0.01,rounding_size=0.08', fc=fc, ec=ec, lw=1))
    ax.text(4.15, y, src, ha='left', va='center', fontsize=10.6, color=INK)
    ax.text(7.55, y, '→  ' + lab, ha='left', va='center', fontsize=10.6, color=INK, fontweight='bold')
    ax.text(11.85, y, st, ha='right', va='center', fontsize=9, fontweight='bold', color=ec)
arrow((3.5, 1.8), (4.0, 1.8))
arrow((5.25, 4.05), (5.25, 5.3), 'targets', tx=(5.75, 4.62))

# ---------------- outputs
outs = [('Time T', ['length ÷ (v_ref × speed ratio)', 'route error ≈ 1 %'], 'DONE'),
        ('Energy E (battery)', ['per path 3–9 % error', 'per 1.5 m: too coarse'], 'PARTIAL'),
        ('Traversability', ['Mz, Mω: predicted ✓', 'speed loss ΔV: not yet'], 'PARTIAL'),
        ('Risk', ['tipping (slope): label only', 'obstacle d_min: label only'], 'LABEL ONLY'),
        ('Discovered area', ['LiDAR label only', 'no predictor yet'], 'LABEL ONLY')]
for i, (t, ls, st) in enumerate(outs):
    y = 6.9 - 1.6 * i
    box(12.4, y, 3.35, 1.4, t, ls, st, fs=12)
    if i < 3:                                   # the planner predicts only time, energy, traversability (Mz, Momega)
        arrow((11.95, 6.4), (12.4, y + 0.7))
# measured-only links from the training labels (no predictor yet)
arrow((11.95, 1.55), (12.4, 4.0), dashed=True, col=MUTED)      # speed loss -> traversability
arrow((11.95, 2.1), (12.4, 2.8), dashed=True, col=MUTED)       # slope / tilt -> risk
arrow((11.95, 1.0), (12.4, 2.55), dashed=True, col=MUTED)      # LiDAR d_min -> risk
arrow((11.95, 0.9), (12.4, 0.95), dashed=True, col=MUTED)      # LiDAR area -> area
ax.text(15.75, 0.12, 'solid = predicted by the model    dashed = measured only (label, no predictor)', fontsize=9.5, color=MUTED, ha='right', va='bottom')

# legend + notes
ax.text(0.25, 0.08, 'Slope as an extra model input (LiDAR) was tested: no gain (results/20261011_slope_check). '
        'LiDAR at run time = local safety (Nav2), not built.', fontsize=9.5, color=MUTED, ha='left', va='bottom')
out = Path(__file__).with_name('io_architecture.png'); fig.savefig(out, dpi=120, facecolor='white'); print(out)

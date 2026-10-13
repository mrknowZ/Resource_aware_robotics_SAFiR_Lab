#!/usr/bin/env python3
"""Clean, symmetric layer diagram of the trajectory-outcome model (professor's input/output list, D-016).
Layers top to bottom, one centred arrow between layers; bold short labels only. Status 2026-10-13
(docs/field/INPUTS_OUTPUTS_LAYER_BY_LAYER.md): green = done, amber = partly done, dashed white = planned.
Writes trajectory_model_clean.{png,pdf,svg}. Run: .venv-terrain/bin/python results/20261013_trajectory_model_figure/make_figure_clean.py
"""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

OUT = Path(__file__).parent
DONE, PART, PLAN, FIXED = '#dcefe3', '#fcebcb', '#ffffff', '#e6ecf6'
NAVY, GOLD, GREY = '#0e1e35', '#b8902a', '#a3adbd'
W, X0 = 12.4, 0.8                     # every layer: same width, same left edge -> symmetric
CX = X0 + W / 2

fig = plt.figure(figsize=(14, 13.2)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 14); ax.set_ylim(0, 13.2); ax.axis('off')
plt.rcParams['font.family'] = 'DejaVu Sans'


def rbox(x, y, w, h, fc, ec=NAVY, lw=1.6, dashed=False, r=0.14):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f'round,pad=0,rounding_size={r}', fc=fc, ec=ec, lw=lw,
                                linestyle=(0, (4, 3)) if dashed else '-'))


def label(x, y, lines, size=13.5):
    ax.text(x, y, '\n'.join(lines), ha='center', va='center', fontsize=size, fontweight='bold', color=NAVY, linespacing=1.35)


def layer(y, h, title):
    rbox(X0, y, W, h, '#f8f9fb', GREY, 1.2, r=0.2)
    ax.text(CX, y + h - 0.28, title, ha='center', va='center', fontsize=14.5, fontweight='bold', color=NAVY)


def row(y, h, items, gap=0.3, pad=0.35):
    """Equal-width boxes centred in the layer."""
    n = len(items); bw = (W - 2 * pad - gap * (n - 1)) / n
    for i, (lines, fc, dashed) in enumerate(items):
        x = X0 + pad + i * (bw + gap); rbox(x, y, bw, h, fc, dashed=dashed); label(x + bw / 2, y + h / 2, lines)
    return [X0 + pad + i * (bw + gap) + bw / 2 for i in range(n)]


def down(y0, y1, x=CX, col=NAVY, lw=2.2):
    ax.add_patch(FancyArrowPatch((x, y0), (x, y1), arrowstyle='-|>', mutation_scale=20, lw=lw, color=col))


# (1) inputs
layer(11.55, 1.5, 'Inputs')
row(11.7, 0.8, [(['UAV aerial view'], DONE, False), (['Trajectory reference', '(x, ẋ)'], PART, False),
                (['Robot type', '(fixed)'], FIXED, False), (['Sensor config', '(fixed)'], FIXED, False)])
down(11.55, 10.95)
# (2) patches
bw = 5.2; rbox(CX - bw / 2, 10.25, bw, 0.7, DONE); label(CX, 10.6, ['1.5 m patches along the path'])
down(10.25, 9.75)
# (3) prediction
layer(6.95, 2.8, 'Prediction from the UAV view')
bw = 5.6; rbox(CX - bw / 2, 8.45, bw, 0.75, DONE); label(CX, 8.825, ['Visual encoder: ResNet18 · DINOv2 · DINOv3'], 12.5)
xs = row(7.1, 0.85, [(['Energy'], PART, False), (['Speed loss ΔV'], PLAN, True), (['Vibration Mz · Mω'], DONE, False)], gap=0.6, pad=1.4)
for x in xs:
    ax.add_patch(FancyArrowPatch((CX + (x - CX) * 0.35, 8.45), (x, 7.95), arrowstyle='-|>', mutation_scale=16, lw=1.6, color=NAVY))
down(6.95, 6.45)
# (4) outputs per path
layer(4.85, 1.6, 'Outputs per path')
row(5.0, 0.85, [(['Time'], DONE, False), (['Energy use'], PART, False), (['Discovered area'], PLAN, True),
                (['Traversability'], PART, False), (['Risk'], PLAN, True)], gap=0.25)
down(4.85, 4.4)
# (5) planner and (6) drive
bw = 5.2; rbox(CX - bw / 2, 3.7, bw, 0.7, DONE); label(CX, 4.05, ['Planner → one path'])
down(3.7, 3.3)
rbox(CX - bw / 2, 2.6, bw, 0.7, PART); label(CX, 2.95, ['Drive the path'])
down(2.6, 2.1)
# (7) measured
layer(0.55, 1.55, 'Measured by the robot')
row(0.7, 0.8, [(['IMU'], DONE, False), (['Gyro'], DONE, False), (['LiDAR'], DONE, False), (['Pose / time'], PART, False),
               (['Battery'], DONE, False)], gap=0.25)
# training loop: one gold arrow on the right, measured -> prediction
gx = X0 + W + 0.35
ax.plot([X0 + W, gx, gx], [1.32, 1.32, 8.35], color=GOLD, lw=2.8, solid_capstyle='round')
ax.add_patch(FancyArrowPatch((gx, 8.35), (X0 + W, 8.35), arrowstyle='-|>', mutation_scale=20, lw=2.8, color=GOLD))
ax.text(gx + 0.12, 4.85, 'trains the model', rotation=90, ha='left', va='center', fontsize=12.5, fontweight='bold', color=GOLD)
# status key (one line)
for i, (t, fc, d) in enumerate((('Done', DONE, False), ('Partly done', PART, False), ('Planned', PLAN, True), ('Fixed', FIXED, False))):
    x = CX - 4.475 + i * 2.35; rbox(x, 0.08, 1.95, 0.36, fc, dashed=d, lw=1.2, r=0.08); label(x + 0.975, 0.26, [t], 11)
for ext in ('png', 'pdf', 'svg'):
    fig.savefig(OUT / f'trajectory_model_clean.{ext}', dpi=200 if ext == 'png' else None, facecolor='white')
print('wrote', OUT / 'trajectory_model_clean.png')

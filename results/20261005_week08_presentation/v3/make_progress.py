#!/usr/bin/env python3
"""'Where we are' chart for the v3 deck. Counts come from docs/reports/WEEKLY_RECORD_2026-09-29_to_2026-10-04.md
(sec. 3 and 6) and the inputs/outputs table (docs/field/PAPER_INPUTS_OUTPUTS.md vs results/20261004_jackal_s1_s2_labels):
paper experiments in simulation 4 of 6 reproduced (Fig. 5, Table I, Fig. 3, transfer; Fig. 4 opposite, Mp open);
real outputs 6 of 8 measured + 2 partial (speed loss, tip over); field conditions 2 of 6 (asphalt, grass; gravel, drone
video, 3 speeds, obstacle pass missing); model on real data 0; Nav2 on the Jackal 0.
Run: .venv-terrain/bin/python results/20261005_week08_presentation/v3/make_progress.py"""
from pathlib import Path
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
rows = [('Paper experiments (sim)', 4, 0, 6), ('Real outputs measured', 6, 2, 8), ('Field conditions recorded', 2, 0, 6),
        ('Model trained on real data', 0, 0, 1), ('Planner on real Jackal', 0, 0, 1)]
fig, ax = plt.subplots(figsize=(8.2, 3.9))
for i, (name, done, part, tot) in enumerate(rows[::-1]):
    ax.barh(i, 100, color='#e6e6e6', height=0.55)
    ax.barh(i, 100 * done / tot, color='#2e7d5b', height=0.55)
    ax.barh(i, 100 * part / tot, left=100 * done / tot, color='#c5a344', height=0.55)
    ax.text(101.5, i, f'{done} of {tot}' + (f' (+{part} partial)' if part else ''), va='center', fontsize=11)
ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows[::-1]], fontsize=12)
ax.set_xlim(0, 135); ax.set_xticks([0, 50, 100]); ax.set_xticklabels(['0 %', '50 %', '100 %'])
for sp in ('top', 'right', 'left'): ax.spines[sp].set_visible(False)
ax.tick_params(axis='y', length=0)
fig.savefig(Path(__file__).parent / 'progress.png', dpi=170, bbox_inches='tight', facecolor='white')
print('wrote progress.png')

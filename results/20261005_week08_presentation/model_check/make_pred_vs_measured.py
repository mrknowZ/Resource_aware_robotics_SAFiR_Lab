#!/usr/bin/env python3
"""Which model maps the held-out track best? Predicted (cost map) vs measured vibration Mz on each strip.
Measured = median Mz of the robot's driven patches on each strip; predicted = mean of the map cells on the strip
(results/20260930_costmap_heldout/seed{0,1,2}/<model>/map_scores.json, averaged over the 3 seeds).
Map error = RMSE of strip cells vs the strip's measured median (no CI: cells are spatially correlated).
Output: pred_vs_measured.json, pred_vs_measured.png
Run: .venv-terrain/bin/python results/20261005_week08_presentation/model_check/make_pred_vs_measured.py"""
import json, statistics as st
from pathlib import Path
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
R = Path(__file__).resolve().parents[3]; O = Path(__file__).parent
C = R / 'results/20260930_costmap_heldout'; P = R / 'results/20261005_week08_presentation/plans'
S = ['smooth', 'fine_gravel', 'coarse_rock']; M = ['resnet18', 'dinov2', 'dinov3']
out = {'models': {}}
for m in M:
    rs = [json.loads((C / f'seed{s}/{m}/map_scores.json').read_text()) for s in (0, 1, 2)]
    d = {k: st.mean(r['regions'][k]['pred_mean'] for r in rs) for k in S}
    d['map_rmse'] = st.mean(r['strip_cells_rmse_vs_measured_median'] for r in rs)
    d['map_rmse_seeds'] = [r['strip_cells_rmse_vs_measured_median'] for r in rs]
    d['order_correct_seeds'] = sum(r['strip_order_correct'] for r in rs)
    d['planned_path_m'] = json.loads((P / f'{m}_s0/drive_plan.json').read_text())['paths']['planned']['length_m']
    out['models'][m] = d
out['measured'] = {k: rs[0]['truth'][k]['median'] for k in S}
out['constant_map_rmse'] = rs[0]['constant_rmse_vs_measured_median']
(O / 'pred_vs_measured.json').write_text(json.dumps(out, indent=1))
fig, ax = plt.subplots(figsize=(7.2, 4.6)); w = 0.2
cols = {'measured': '#555555', 'resnet18': '#c0392b', 'dinov2': '#2e86c1', 'dinov3': '#d4ac0d'}
names = {'measured': 'Measured (robot IMU)', 'resnet18': 'ResNet18', 'dinov2': 'DINOv2', 'dinov3': 'DINOv3'}
for j, key in enumerate(['measured'] + M):
    vals = [out['measured'][k] if key == 'measured' else out['models'][key][k] for k in S]
    xs = [i + (j - 1.5) * w for i in range(3)]
    ax.bar(xs, vals, w, color=cols[key], label=names[key])
    for x, v in zip(xs, vals): ax.text(x, v + 0.02, f'{v:.2f}', ha='center', fontsize=8.5)
ax.set_xticks(range(3)); ax.set_xticklabels(['Smooth', 'Fine gravel', 'Coarse rock'], fontsize=11)
ax.set_ylabel('vibration Mz'); ax.legend(frameon=False, fontsize=9.5, loc='upper left')
ax.set_title('Held-out track: predicted (map) vs measured, mean of 3 seeds', fontsize=11)
for sp in ('top', 'right'): ax.spines[sp].set_visible(False)
fig.savefig(O / 'pred_vs_measured.png', dpi=170, bbox_inches='tight', facecolor='white')
for m in M: print(m, {k: round(v, 3) if isinstance(v, float) else v for k, v in out['models'][m].items() if k != 'map_rmse_seeds'})

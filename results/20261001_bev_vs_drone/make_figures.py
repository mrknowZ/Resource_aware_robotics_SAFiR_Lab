"""Summary figure: drone vs front-camera (BEV) RMSE on identical samples. Run with .venv-terrain/bin/python."""
import json, pathlib
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
D = pathlib.Path(__file__).parent
tests = [('compare_loro', 'Training track\n(leave-one-run-out, 560)'),
         ('compare_transfer', 'Held-out track\n(rearranged, 328)'),
         ('compare_transfer_reg1m', 'Held-out track,\ndrone error ≤ 1 m (270)')]
models = ['resnet18', 'dinov2', 'dinov3', 'colour ridge']; names = ['ResNet18', 'DINOv2', 'DINOv3', 'Colour']
fig, ax = plt.subplots(1, 3, figsize=(15, 4.8), sharey=True)
for a, (folder, title) in zip(ax, tests):
    c = json.loads((D / folder / 'view_comparison.json').read_text())
    x = np.arange(len(models)); w = .38
    rd = [c['models'][m]['rmse_drone'] for m in models]; rf = [c['models'][m]['rmse_front'] for m in models]
    a.bar(x - w/2, rd, w, color='#0E1F33', label='drone (nadir)'); a.bar(x + w/2, rf, w, color='#CEA434', label='front camera (BEV)')
    a.axhline(c['constant_rmse'], color='grey', ls='--', lw=1, label=f"constant ({c['constant_rmse']:.3f})")
    for i, m in enumerate(models):
        r = c['models'][m]; mark = 'drone ✓' if r['drone_better'] else 'front ✓' if r['front_better'] else 'n.s.'
        a.text(i, max(rd[i], rf[i]) + .02, f"{r['drone_improvement_pct']:+.0f} %\n{mark}", ha='center', fontsize=8)
    a.set_xticks(x, names); a.set_title(title, fontsize=10); a.grid(axis='y', alpha=.3)
ax[0].set_ylabel('RMSE of predicted Mz (lower is better)'); ax[0].legend(fontsize=8, loc='upper left')
fig.suptitle('Drone vs front camera on identical samples (simulation). % = drone improvement 100·(front−drone)/front; '
             '✓ = 95 % CI excludes 0', fontsize=10, fontweight='bold')
fig.tight_layout(); fig.savefig(D / 'drone_vs_front.png', dpi=140)

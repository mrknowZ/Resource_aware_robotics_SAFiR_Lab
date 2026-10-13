#!/usr/bin/env python3
"""Paper-style Fig. 3 (Fortin et al., arXiv 2409.18253): top = rows of one terrain patch each, the UAV view on the left
and the same patch seen by the robot's front camera at increasing distance; bottom = RMSE of Mz vs distance (1 m bins)
with the UAV result as a reference line. REAL Jackal, session 3, depth-measured mount, ResNet18 3 seeds.
Inputs: fig3.json (make_fig3.py), the drone predictions of Table I, datasets/20261012_SAFIR_dataset/patches/.
Writes fig3_paper_style.png. Run: .venv-terrain/bin/python results/20261013_fig3_distance/make_fig3_paper.py
"""
import glob
import json
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]; O = Path(__file__).parent
D = ROOT / 'datasets/20261012_SAFIR_dataset/patches'
ROWS = (('s3r2_R2M1_00321', 'grass'), ('s3r1_R1M1_00862', 'loose gravel'), ('s3r1_R1M1_00485', 'concrete'))
BINS = [(2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 9.5)]
BLUE, ORANGE, INK, MUTED = '#2f6fb2', '#d9822b', '#1F2A44', '#5B6478'


def drone_rmse(m='Mz', nb=2000):
    S = {s['patch_id']: s for s in json.load(open(D / 'pair_drone/dataset.json'))['samples']}; acc = {}
    for f in glob.glob(str(ROOT / f'results/20261012_SAFIR_dataset/resnet18_drone_front/drone_{m}/fold_*/resnet18_s*_ev/predictions.json')):
        for r in json.load(open(f)):
            acc.setdefault(r['patch_id'], [r['target'], []])[1].append(r['resnet18'])
    rows = [(S[k]['site_id'], (np.mean(p) - t) ** 2) for k, (t, p) in acc.items()]
    sites = sorted({r[0] for r in rows}); by = {s: [r[1] for r in rows if r[0] == s] for s in sites}; rng = np.random.default_rng(0)
    bs = [np.sqrt(np.mean(np.concatenate([by[s] for s in rng.choice(sites, len(sites))]))) for _ in range(nb)]
    return float(np.sqrt(np.mean([r[1] for r in rows]))), np.percentile(bs, [2.5, 97.5])


def main():
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    F = {s['patch_id']: s for s in json.load(open(D / 'pair_front_all/dataset.json'))['samples']}
    U = {s['patch_id']: s for s in json.load(open(D / 'pair_drone/dataset.json'))['samples']}
    fig = plt.figure(figsize=(12, 10.5))
    gs = fig.add_gridspec(len(ROWS) + 1, len(BINS) + 1, height_ratios=[1] * len(ROWS) + [2.6], hspace=0.12, wspace=0.06,
                          left=0.08, right=0.98, top=0.95, bottom=0.07)
    for i, (pid, surf) in enumerate(ROWS):
        ax = fig.add_subplot(gs[i, 0]); ax.imshow(Image.open(D / 'pair_drone' / U[pid]['image'])); ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values():
            s.set_color(BLUE); s.set_linewidth(3)
        ax.set_ylabel(surf, fontsize=12, fontweight='bold', color=INK)
        if i == 0:
            ax.set_title('UAV', fontsize=12, fontweight='bold', color=BLUE)
        for j, (lo, hi) in enumerate(BINS):
            ax = fig.add_subplot(gs[i, j + 1]); ax.set_xticks([]); ax.set_yticks([])
            V = [v for v in F[pid]['views'] if lo <= v['distance_m'] < hi]
            if V:
                v = min(V, key=lambda v: abs(v['distance_m'] - (lo + hi) / 2)); ax.imshow(Image.open(D / 'pair_front_all' / v['image']))
                ax.text(0.04, 0.06, f"{v['distance_m']:.1f} m", transform=ax.transAxes, fontsize=10, fontweight='bold', color='white',
                        bbox=dict(boxstyle='round,pad=0.15', fc='black', alpha=0.55, ec='none'))
            for s in ax.spines.values():
                s.set_color(ORANGE); s.set_linewidth(2)
            if i == 0:
                ax.set_title(f'UGV {lo}–{hi:g} m', fontsize=11, fontweight='bold', color=ORANGE)
    # bottom graph: Mz RMSE vs distance, UAV reference line
    R = json.load(open(O / 'fig3.json'))['Mz']; ax = fig.add_subplot(gs[len(ROWS), :])
    x = np.arange(len(R)); y = np.array([r['front'] for r in R]); ci = np.array([r['front_ci'] for r in R])
    du, dci = drone_rmse('Mz')
    ax.axhspan(dci[0], dci[1], color=BLUE, alpha=0.12, lw=0)
    ax.axhline(du, color=BLUE, lw=2.4, ls='--', label=f'UAV (all 887 patches): {du:.3f}')
    ax.errorbar(x, y, yerr=[y - ci[:, 0], ci[:, 1] - y], fmt='o-', color=ORANGE, lw=2.4, ms=9, capsize=5, label='UGV front camera')
    for i, r in enumerate(R):
        ax.annotate(f"{r['front']:.3f}", (i, r['front']), xytext=(12, -4), textcoords='offset points', fontsize=10, color=INK)
    ax.set_xticks(x); ax.set_xticklabels([f"{r['bin']} m\n(n={r['n_views']})" for r in R], fontsize=10.5, color=INK)
    ax.set_xlabel('Distance of the patch from the robot front camera', fontsize=12, color=INK)
    ax.set_ylabel('RMSE of Mz (lower is better)', fontsize=12, color=INK)
    ax.grid(axis='y', color='#e3e6ea'); ax.spines[['top', 'right']].set_visible(False); ax.legend(frameon=False, fontsize=11, loc='upper left')
    fig.savefig(O / 'fig3_paper_style.png', dpi=150, facecolor='white'); print(O / 'fig3_paper_style.png', du, dci)


if __name__ == '__main__':
    main()

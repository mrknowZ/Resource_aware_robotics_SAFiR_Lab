#!/usr/bin/env python3
"""Paper Fig. 3 on the REAL Jackal (session 3): prediction error vs distance of the patch from the front camera.

Front (UGV): ResNet18 trained on front patches of ALL distances (front_all_<metric>/, 3 seeds averaged, every test view
predicted; depth-measured mount). Drone (UAV): the Table I drone models on the SAME patches
(results/20261012_SAFIR_dataset/resnet18_drone_front/drone_<metric>/, 3 seeds averaged). For every distance bin both
RMSEs are computed on the same patches (drone: one prediction per patch, front: every view in the bin).
95 % CI: cluster bootstrap over 10 m site blocks (site_id), 2000 resamples. Writes fig3_distance.png, FIG3.md, fig3.json.
Run: .venv-terrain/bin/python results/20261013_fig3_distance/make_fig3.py
"""
import glob
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]; O = Path(__file__).parent
DRONE = ROOT / 'results/20261012_SAFIR_dataset/resnet18_drone_front'
S = {s['patch_id']: s for s in json.load(open(ROOT / 'datasets/20261012_SAFIR_dataset/patches/pair_drone/dataset.json'))['samples']}
BINS = [(2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 9.5)]
METRICS = (('Mz', 'Vibration Mz'), ('Momega', 'Bumpiness Mω'))


def front_views(m):
    acc = {}
    for f in glob.glob(str(O / f'front_all_{m}/fold_*/resnet18_s*_ev/views_predictions.json')):
        for r in json.load(open(f)):
            k = (r['patch_id'], r['view']); acc.setdefault(k, [r['target'], r['distance_m'], []])[2].append(r['resnet18'])
    return [(k[0], t, d, float(np.mean(p))) for k, (t, d, p) in acc.items()]


def drone(m):
    acc = {}
    for f in glob.glob(str(DRONE / f'drone_{m}/fold_*/resnet18_s*_ev/predictions.json')):
        for r in json.load(open(f)):
            acc.setdefault(r['patch_id'], [r['target'], []])[1].append(r['resnet18'])
    return {k: (t, float(np.mean(p))) for k, (t, p) in acc.items()}


def boot(rows, nb=2000, seed=0):
    """rows: list of (site, sq_err_front, sq_err_drone) -> RMSE front, drone, CIs (cluster bootstrap by site)."""
    rng = np.random.default_rng(seed); sites = sorted({r[0] for r in rows}); by = {s: [r for r in rows if r[0] == s] for s in sites}
    rm = lambda R, i: float(np.sqrt(np.mean([r[i] for r in R])))
    bf, bd = [], []
    for _ in range(nb):
        R = [r for s in rng.choice(sites, len(sites)) for r in by[s]]; bf.append(rm(R, 1)); bd.append(rm(R, 2))
    return rm(rows, 1), rm(rows, 2), np.percentile(bf, [2.5, 97.5]).tolist(), np.percentile(bd, [2.5, 97.5]).tolist()


def main():
    res = {}
    for m, _ in METRICS:
        F, D = front_views(m), drone(m); res[m] = []
        for lo, hi in BINS:
            V = [v for v in F if lo <= v[2] < hi and v[0] in D]
            rows = [(S[p]['site_id'], (pf - t) ** 2, (D[p][1] - D[p][0]) ** 2) for p, t, d, pf in V]
            if len(rows) < 30:
                continue
            f_, d_, fci, dci = boot(rows)
            res[m].append(dict(bin=f'{lo}–{hi:g}', mid=(lo + hi) / 2 if hi < 9 else 7.5, n_views=len(rows),
                               n_patches=len({v[0] for v in V}), front=f_, front_ci=fci, drone=d_, drone_ci=dci))
    json.dump(res, open(O / 'fig3.json', 'w'), indent=1)
    L = ['# Paper Fig. 3 on the real Jackal: error vs distance from the front camera (session 3)', '',
         'ResNet18 (paper protocol, 3 seeds), depth-measured camera mount, same 5 spatial folds as Table I. Front: trained on',
         'all distances, every test view scored. Drone: the Table I drone models, on the same patches as each bin.',
         '95 % CI: cluster bootstrap over 10 m site blocks.', '']
    for m, lab in METRICS:
        L += [f'## {lab}', '', '| distance (m) | front views | patches | FRONT RMSE [95 % CI] | DRONE RMSE same patches [95 % CI] |', '|---|---|---|---|---|']
        L += [f"| {r['bin']} | {r['n_views']} | {r['n_patches']} | {r['front']:.4f} [{r['front_ci'][0]:.4f}, {r['front_ci'][1]:.4f}] | "
              f"{r['drone']:.4f} [{r['drone_ci'][0]:.4f}, {r['drone_ci'][1]:.4f}] |" for r in res[m]]
        L.append('')
    (O / 'FIG3.md').write_text('\n'.join(L) + '\n')
    # ---------- figure: one panel per metric; front = orange points, drone = blue points, both with 95 % CI
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    BLUE, ORANGE, INK, MUTED = '#2f6fb2', '#d9822b', '#1F2A44', '#5B6478'
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.6), constrained_layout=True)
    for ax, (m, lab) in zip(axs, METRICS):
        R = res[m]; x = np.arange(len(R))
        for off, key, col, name in ((-0.1, 'front', ORANGE, 'Robot front camera (UGV)'), (0.1, 'drone', BLUE, 'Drone (UAV), same patches')):
            y = np.array([r[key] for r in R]); ci = np.array([r[f'{key}_ci'] for r in R])
            ax.errorbar(x + off, y, yerr=[y - ci[:, 0], ci[:, 1] - y], fmt='o-', color=col, lw=2, ms=8, capsize=4, label=name)
        ax.set_xticks(x); ax.set_xticklabels([r['bin'] for r in R]); ax.set_xlabel('Distance of the patch ahead of the front camera (m)', color=INK)
        ax.set_ylabel(f'RMSE  {lab}  (lower is better)', color=INK); ax.set_title(lab, color=INK, fontsize=13, fontweight='bold')
        ax.grid(axis='y', color='#e3e6ea'); ax.spines[['top', 'right']].set_visible(False); ax.tick_params(colors=MUTED)
        for i, r in enumerate(R):
            ax.annotate(f"n={r['n_views']}", (i, ax.get_ylim()[0]), xytext=(0, 4), textcoords='offset points', ha='center', fontsize=8.5, color=MUTED)
    axs[0].legend(frameon=False, loc='upper left')
    fig.savefig(O / 'fig3_distance.png', dpi=160); print('\n'.join(L))


if __name__ == '__main__':
    main()

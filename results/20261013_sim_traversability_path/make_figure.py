#!/usr/bin/env python3
"""SIMULATION (field E, paper Fig. 5): add ONE traversability path to the three per-metric paths, and pick one path.

Traversability map = mean of the normalised Mz and Momega predictions (costmap/, built 2026-10-13); planned with exactly
the settings of results/20261002_paper_completion/e4_fig5/run_plan.sh -> plan_traversability/ (NOT driven).
Scores: every planned path on the predicted maps (normalised, value x metres); the three driven paths and the baseline
also MEASURED (3 drives each, drive_test_analysis). Choice: ml.costmap.multiobjective.choose on the measured values.
Figure: the Mz map, the 12 driven tracks, the planned traversability path; no title.
Run from the repository root: .venv-terrain/bin/python results/20261013_sim_traversability_path/make_figure.py
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT))
from ml.costmap import multiobjective as mo  # noqa: E402

E = ROOT / 'results/20261002_paper_completion/e4_fig5'; O = Path(__file__).resolve().parent
PLANS = {'Mz': E / 'plan_Mz', 'Momega': E / 'plan_Momega', 'Mp_sim': E / 'plan_Mp_sim', 'traversability': O / 'plan_traversability'}
COL = {'shortest': '#ffffff', 'Mz': '#00e5ff', 'Momega': '#39ff14', 'Mp_sim': '#ffd400', 'traversability': '#ff2d55'}
TRAV_DRIVES = ['experiments/20261013_002850_trv_trav02_capture', 'experiments/20261013_003057_trv_trav03_capture']
LAB = {'shortest': 'base (shortest)', 'Mz': 'Mz', 'Momega': 'Momega', 'Mp_sim': 'Mpsim', 'traversability': 'Traversability (Mz + Momega)'}


def maps():
    out = {}
    for k in ('Mz', 'Momega', 'Mp_sim'):
        z = np.load(E / f'costmap/{k}/resnet18/costmap.npz'); n = json.load(open(E / f'costmap/{k}/resnet18/patches.json'))['train_config']['normalization']
        out[k] = (z['mean'] - n['min']) / (n['max'] - n['min'])
    return out, z['grid']


def integral(path_en, m, grid):
    x0, y0, c, rows, cols = grid; p = np.asarray(path_en, float); s = 0.0
    for a, b in zip(p[:-1], p[1:]):
        mid = (a + b) / 2; col, row = int((mid[0] - x0) / c), int((mid[1] - y0) / c)
        v = m[row, col] if 0 <= row < int(rows) and 0 <= col < int(cols) else np.nan
        s += float(np.hypot(*(b - a))) * (v if np.isfinite(v) else 0.0)
    return s


def main():
    M, grid = maps(); paths = {}
    for k, d in PLANS.items():
        plan = json.load(open(d / 'drive_plan.json'))['paths']; paths[k] = plan['planned']['waypoints_en']
    paths['shortest'] = json.load(open(PLANS['Mz'] / 'drive_plan.json'))['paths']['shortest']['waypoints_en']
    pred = {k: dict(tag=k, length_m=float(np.sum(np.hypot(*np.diff(np.asarray(p), axis=0).T))),
                    **{f'pred_{m}': integral(p, M[m], grid) for m in M}) for k, p in paths.items()}
    drives = json.load(open(E / 'drive_test_analysis/drive_test_summary.json'))['drives']
    name = {'shortest': 'shortest', 'Mz': 'Mz', 'Momega': 'Momega', 'Mp_sim': 'Mp_sim'}
    meas = {}
    for k in name:
        tag = {'shortest': 'base', 'Mz': 'Mz', 'Momega': 'Momega', 'Mp_sim': 'Mpsim'}[k]
        D = [d for d in drives if Path(d['capture']).name.split('_e4_')[1].rstrip('_capture').rstrip('0123456789') == tag]
        meas[k] = dict(tag=k, n_drives=len(D), length_m=float(np.mean([d['track_length_m'] for d in D])),
                       mz_integral=float(np.mean([d['measured_Mz_x_m'] for d in D])), momega_integral=float(np.mean([d['measured_Momega_x_m'] for d in D])),
                       energy=float(np.mean([d['measured_Mp_sim_total'] for d in D])))
    profiles = {'traversability (Mz + Momega)': dict(mz_integral=1, momega_integral=1),
                'traversability + Mp_sim': dict(mz_integral=1, momega_integral=1, energy=1)}
    choice = {p: mo.choose(list(meas.values()), w, 'shortest', ('mz_integral', 'momega_integral', 'energy', 'length_m'), 0.05)
              for p, w in profiles.items()}
    json.dump(dict(note='SIMULATION field E. predicted = normalised map value x metres along the PLANNED path; measured = mean of the 3 driven '
                        'drives (Mp_sim is a commanded-energy proxy, not power). The traversability path was planned, NOT driven.',
                   predicted=pred, measured=meas, choice={p: dict(chosen=c[0], J=c[1], pareto=c[2]) for p, c in choice.items()}),
              open(O / 'scores.json', 'w'), indent=1)
    # ---------- figure (same look as fig5_field_E.png top panel, no title)
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    z = np.load(E / 'costmap/Mz/resnet18/costmap.npz'); x0, y0, c, rows, cols = z['grid']
    spec = json.load(open(E / 'field_E_spec.json'))
    fig, ax = plt.subplots(figsize=(9.5, 4.6), constrained_layout=True)
    im = ax.imshow(np.ma.masked_invalid(z['mean']), origin='lower', cmap='magma', vmin=0, vmax=1.6, extent=[x0, x0 + cols * c, y0, y0 + rows * c])
    for st in spec['strips']:
        pg = np.asarray(st['polygon_ne_m']); ax.plot(np.r_[pg[:, 1], pg[0, 1]], np.r_[pg[:, 0], pg[0, 0]], ls='--', lw=1,
                                                     color='#ffffff' if 'gravel' in st['surface'] else '#4fc3f7', alpha=0.8)
    done = set()
    for d in drives:
        k = {'base': 'shortest', 'Mz': 'Mz', 'Momega': 'Momega', 'Mpsim': 'Mp_sim'}[next(t for t in ('Momega', 'Mpsim', 'base', 'Mz') if Path(d['capture']).name.split('_e4_')[1].startswith(t))]
        p = np.loadtxt(ROOT / d['capture'] / 'Husky1/pose_world_frame.txt', usecols=(1, 2))   # columns: N, E
        ax.plot(p[:, 1], p[:, 0], color=COL[k], lw=1.6, label=None if k in done else f'{LAB[k]} (driven ×3)'); done.add(k)
    for i, cap in enumerate(TRAV_DRIVES):   # traversability path DRIVEN on 13 Oct (rebuilt field E)
        p = np.loadtxt(ROOT / cap / 'Husky1/pose_world_frame.txt', usecols=(1, 2))
        ax.plot(p[:, 1], p[:, 0], color=COL['traversability'], lw=2.6,
                label=f'Traversability Mz + Momega (driven ×{len(TRAV_DRIVES)})' if i == 0 else None)
    ax.set_xlim(-6, 50); ax.set_ylim(-292, -262); ax.set_xlabel('East (m)'); ax.set_ylabel('North (m)')
    ax.legend(loc='lower right', fontsize=8, framealpha=0.85); fig.colorbar(im, ax=ax, fraction=0.035, label='predicted Mz')
    fig.savefig(O / 'fig5_with_traversability.png', dpi=110); plt.close(fig)
    print(json.dumps(dict(predicted=pred, measured=meas, choice={p: c[0] for p, c in choice.items()}), indent=1))


if __name__ == '__main__':
    main()

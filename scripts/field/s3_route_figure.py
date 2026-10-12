#!/usr/bin/env python3
"""Paper-Fig.-5-style figure for one REAL session-3 corridor: drone map, predicted cost maps (Mz, Mω, Mp) with the
shortest route and each metric's least-cost route, plus a check of the map against what the robot MEASURED on the path
it actually drove (in-sample: the final models were trained on these patches, so this shows map fidelity, not skill).

Usage: s3_route_figure.py --corridor r1|r2 --out PNG   (run with .venv-terrain/bin/python)
"""
if __package__:
    from .output_safety import guard_outputs, add_overwrite_argument
else:
    from output_safety import guard_outputs, add_overwrite_argument
import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
DEP = ROOT / 'results/20261010_s3_deployment'
LAB = ROOT / 'results/20261008_jackal_s3_drone_patches/labels_smooth05'
INK, INK2, GRID, BG = '#1a1a19', '#5f5e59', '#e6e5e0', '#fcfcfb'
SHORT, BEST = '#1a1a19', '#e34948'
NAME = {'Mz': 'Vibration Mz', 'Momega': 'Bumpiness Mω', 'E_motor_J': 'Energy Mp (J per 1.5 m)'}
plt.rcParams.update({'font.size': 10, 'figure.facecolor': BG, 'savefig.facecolor': BG, 'axes.titlecolor': INK,
                     'axes.labelcolor': INK2, 'xtick.color': INK2, 'ytick.color': INK2})


def route(path):
    return np.array(json.load(open(path))['waypoints_odom'])


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--corridor', required=True); ap.add_argument('--out', required=True)
    add_overwrite_argument(ap)
    a = ap.parse_args(); c = a.corridor
    guard_outputs([a.out], overwrite=a.overwrite)
    m = np.load(DEP / f'mosaic_{c}.npz'); rgb = m['rgb'][..., ::-1]; res = float(m['res']); x0, y0 = float(m['x0']), float(m['y0'])
    H, W = rgb.shape[:2]; ext_m = [x0, x0 + W * res, y0, y0 + H * res]
    k = max(1, int(round(0.05 / res))); small = rgb[::k, ::k]; valid = m['valid'][::k, ::k]
    img = np.where(valid[..., None], small, 252).astype(np.uint8)
    ses = 's3r1' if c == 'r1' else 's3r2'
    cz = np.load(DEP / f'{c}_Mz/costmap.npz'); czc = cz['cost']; czx, czy, czs = float(cz['x0']), float(cz['y0']), float(cz['cell'])
    L = list(csv.DictReader(open(LAB / f'{ses}_patch_1p5m.csv')))
    px = np.array([float(r['x']) for r in L]); py = np.array([float(r['y']) for r in L])
    ii0 = ((py - czy) / czs).astype(int); jj0 = ((px - czx) / czs).astype(int)
    on = (ii0 >= 0) & (ii0 < czc.shape[0]) & (jj0 >= 0) & (jj0 < czc.shape[1])
    on[on] = np.isfinite(czc[ii0[on], jj0[on]])
    L = [r for r, o in zip(L, on) if o]; px, py = px[on], py[on]          # only the part the drone filmed
    metrics = ['Mz', 'Momega', 'E_motor_J']
    fig = plt.figure(figsize=(16, 9.5)); gs = fig.add_gridspec(2, 4, height_ratios=[3, 1.25])
    sm = {mt: json.load(open(DEP / f'{c}_{mt}/routes_summary.json')) for mt in metrics}
    rs = route(DEP / f'{c}_Mz/route_shortest.json')
    fin = np.argwhere(np.isfinite(czc)); fy, fx = czy + fin[:, 0] * czs, czx + fin[:, 1] * czs
    xlim = (fx.min() - 4, fx.max() + 4); ylim = (fy.min() - 4, fy.max() + 4)
    ax = fig.add_subplot(gs[0, 0]); ax.imshow(img, origin='lower', extent=ext_m); map_axes = [ax]
    seg = np.r_[False, np.hypot(np.diff(px), np.diff(py)) > 2]
    ax.plot(np.where(seg, np.nan, px), py, color='#1baf7a', linewidth=1.2, label='path the robot drove (filmed part)')
    ax.plot(*rs[0], 'o', color=INK, markersize=8); ax.plot(*rs[-1], 's', color=INK, markersize=8)
    ax.set_title('Drone map (stitched video)', loc='left', fontsize=11); ax.legend(frameon=False, fontsize=8, loc='lower left')
    for i, mt in enumerate(metrics):
        cm = np.load(DEP / f'{c}_{mt}/costmap.npz'); cost = cm['cost']; cx0, cy0, cell = float(cm['x0']), float(cm['y0']), float(cm['cell'])
        ax = fig.add_subplot(gs[0, i + 1]); ax.imshow(img, origin='lower', extent=ext_m, alpha=0.55); map_axes.append(ax)
        lo, hi = np.nanpercentile(cost, [5, 95])
        im = ax.imshow(np.ma.masked_invalid(cost), origin='lower', cmap='Blues', vmin=lo, vmax=hi, alpha=0.85,
                       extent=[cx0, cx0 + cost.shape[1] * cell, cy0, cy0 + cost.shape[0] * cell])
        rb = route(DEP / f'{c}_{mt}/route_least_cost.json')
        ax.plot(rs[:, 0], rs[:, 1], color=SHORT, linewidth=2, linestyle=(0, (4, 3)), label='shortest')
        ax.plot(rb[:, 0], rb[:, 1], color=BEST, linewidth=2.5, label=f'least {NAME[mt].split()[0].lower()}')
        s, b = sm[mt]['shortest'], sm[mt]['least_cost']
        pct = 100 * (b['mean_pred'] - s['mean_pred']) / s['mean_pred']
        ax.set_title(f"{NAME[mt]}\nshortest {s['length_m']:.0f} m · best {b['length_m']:.0f} m, predicted {pct:+.0f} %", loc='left', fontsize=10)
        ax.legend(frameon=False, fontsize=8, loc='lower left'); cb = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.01); cb.ax.tick_params(labelsize=8)
    for axx in map_axes:
        axx.set_xlim(*xlim); axx.set_ylim(*ylim); axx.set_aspect('equal'); axx.set_xticks([]); axx.set_yticks([])
    # bottom: measured vs predicted along the driven path (by distance driven)
    for i, mt in enumerate(metrics):
        cm = np.load(DEP / f'{c}_{mt}/costmap.npz'); cost = cm['cost']; cx0, cy0, cell = float(cm['x0']), float(cm['y0']), float(cm['cell'])
        ii = ((py - cy0) / cell).astype(int); jj = ((px - cx0) / cell).astype(int)
        ok = (ii >= 0) & (ii < cost.shape[0]) & (jj >= 0) & (jj < cost.shape[1]); pred = np.full(len(px), np.nan)
        pred[ok] = cost[ii[ok], jj[ok]]; meas = np.array([float(r[mt]) for r in L])
        d = np.r_[0, np.cumsum(np.hypot(np.diff(px), np.diff(py)))]; d[np.r_[False, np.hypot(np.diff(px), np.diff(py)) > 2]] = np.nan
        f = np.isfinite(pred)
        rk = lambda v: np.argsort(np.argsort(v)); rho = np.corrcoef(rk(pred[f]), rk(meas[f]))[0, 1] if f.sum() > 10 else np.nan
        ax = fig.add_subplot(gs[1, i + 1] if i < 3 else gs[1, 0])
        dist = np.arange(len(meas)) * 0.3; gap = np.r_[False, np.hypot(np.diff(px), np.diff(py)) > 2]
        mm = np.where(gap | ~f, np.nan, meas); pp = np.where(gap | ~f, np.nan, pred)
        ax.plot(dist, mm, color='#8a8984', linewidth=0.8, label='measured by the robot')
        ax.plot(dist, pp, color=BEST, linewidth=1.4, label='predicted from drone map')
        ax.set_title(f'Along the driven path — Spearman {rho:.2f} (in-sample)', loc='left', fontsize=9)
        ax.set_xlabel('distance along path (m)', fontsize=8); ax.grid(color=GRID); ax.tick_params(labelsize=8)
        ax.spines[['top', 'right']].set_visible(False)
        if i == 0:
            ax.legend(frameon=False, fontsize=8)
    ax = fig.add_subplot(gs[1, 0]); ax.axis('off')
    ax.text(0, 0.95, 'How to read this', fontsize=11, color=INK, va='top', weight='bold')
    ax.text(0, 0.75, '• Darker blue = higher predicted cost.\n• Black dashed = shortest route; red = route the\n  model prefers for that metric.\n'
            '• Percent = predicted change vs shortest.\n• Bottom: map vs robot measurements on the driven\n  path (the model saw these patches: fidelity check).\n'
            '• Predictions only — nothing was driven on the\n  red routes. The model matches surface type, not\n  finer detail (cross-validated results).',
            fontsize=8.5, color=INK2, va='top')
    fig.suptitle(f'Route planning from the drone video — corridor {c.upper()} (real Jackal, session 3)', x=0.01, ha='left', fontsize=13, color=INK)
    fig.tight_layout(); fig.savefig(a.out, dpi=150); print(a.out)


if __name__ == '__main__':
    main()

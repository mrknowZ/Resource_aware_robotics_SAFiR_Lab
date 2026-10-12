#!/usr/bin/env python3
"""Paper Table I / Fig. 3 / Fig. 4 on REAL session-3 data (PROTOCOL.md Addendum D). Read-only on results.

Table I: for each metric and backbone, RMSE of drone (UAV) and front-camera (UGV) out-of-fold predictions on the SAME
885 patches, per surface and whole; paired cluster bootstrap over blocks for RMSE(UGV) − RMSE(UAV) and the paper's
100·(UGV − UAV)/UGV. Fig. 3: front_all `views_predictions.json` RMSE per 1 m camera-distance bin. Fig. 4: blur ablation
RMSE per simulated distance (fig4_blur_Mz/dXX). Writes TABLE1.md, table1.json, fig_table1.png, fig3_distance.png,
fig4_blur.png into the results folder. Run with .venv-terrain/bin/python.
"""

if __package__:
    from .output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
else:
    try:
        from output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
    except ModuleNotFoundError:  # importlib file-based loading from repository tests
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
import glob
import json
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
O = ROOT / 'results/20261010_s3_front_camera'
S = {s['patch_id']: s for s in json.load(open(ROOT / 'datasets/20261010_jackal_s3_pair_drone/dataset.json'))['samples']}
SURF = ['asphalt', 'concrete', 'grass', 'gravel_packed', 'gravel_loose', 'transition']
INK, INK2, GRID, BG = '#1a1a19', '#5f5e59', '#e6e5e0', '#fcfcfb'
UAV, UGV = '#2a78d6', '#eb6834'
plt.rcParams.update({'font.size': 10, 'axes.edgecolor': GRID, 'axes.labelcolor': INK2, 'xtick.color': INK2, 'ytick.color': INK2,
                     'axes.grid': True, 'grid.color': GRID, 'axes.axisbelow': True, 'figure.facecolor': BG, 'axes.facecolor': BG,
                     'savefig.facecolor': BG, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.titlecolor': INK})


def preds(run, model):
    P = defaultdict(list)
    for f in glob.glob(str(O / run / 'fold_*' / f'{model}_s*_ev' / 'predictions.json')):
        for r in json.load(open(f)):
            P[r['patch_id']].append(r[model])
    return {k: float(np.mean(v)) for k, v in P.items()}


def main():
    overwrite = consume_overwrite_flag()
    guard_outputs([O / 'table1.json', O / 'TABLE1.md', O / 'fig_table1.png', O / 'fig3_fig4.png'], overwrite=overwrite)
    rng = np.random.default_rng(0); res = {}; L = ['# Table I on REAL Jackal data — drone (UAV) vs front camera (UGV), same 885 patches', '',
        'Out-of-fold RMSE, seeds averaged; 5 spatial-block folds. Δ = RMSE_UGV − RMSE_UAV (> 0: drone better); paper figure = 100·Δ/RMSE_UGV. '
        '95 % paired cluster bootstrap over blocks (5000). Front-camera mount ESTIMATED (0.50 m, 3.5° up), not measured.', '']
    for metric, models in (('Mz', ('resnet18', 'dinov2', 'dinov3')), ('Momega', ('resnet18',)), ('E_motor_J', ('resnet18',))):
        for m in models:
            pu, pg = preds(f'pair_drone_{metric}', m), preds(f'pair_front_{metric}', m)
            ids = sorted(set(pu) & set(pg) & set(S))
            if len(ids) != len(S):
                raise SystemExit(f'{metric} {m}: coverage {len(ids)} of {len(S)}')
            y = np.array([S[i][metric] for i in ids]); a = np.array([pu[i] for i in ids]); b = np.array([pg[i] for i in ids])
            sf = np.array([S[i]['terrain'] for i in ids]); blk = np.array([S[i]['run_id'] for i in ids])
            ub = np.unique(blk); mem = {k: np.flatnonzero(blk == k) for k in ub}
            rmse = lambda p, ix: float(np.sqrt(np.mean((p[ix] - y[ix]) ** 2)))
            rows = {}
            for name, sel in [('whole', np.ones(len(y), bool))] + [(s, sf == s) for s in SURF]:
                if sel.sum() < 10:
                    continue
                ix = np.flatnonzero(sel); d, pc = [], []
                for _ in range(5000):
                    bb = rng.choice(ub, len(ub)); jx = np.concatenate([mem[k][sel[mem[k]]] for k in bb])
                    if len(jx) < 5:
                        continue
                    ru, rg = rmse(a, jx), rmse(b, jx); d.append(rg - ru); pc.append(100 * (rg - ru) / rg)
                ru, rg = rmse(a, ix), rmse(b, ix)
                rows[name] = dict(n=int(sel.sum()), uav=ru, ugv=rg, delta=rg - ru, delta_ci=list(np.percentile(d, [2.5, 97.5])),
                                  pct=100 * (rg - ru) / rg, pct_ci=list(np.percentile(pc, [2.5, 97.5])))
            res[f'{metric}|{m}'] = rows
            fmt = (lambda v: f'{v:.1f}') if metric == 'E_motor_J' else (lambda v: f'{v:.4f}' if metric == 'Momega' else f'{v:.3f}')
            L += [f'## {metric} — {m}', '', '| subset | n | RMSE UAV | RMSE UGV | UGV − UAV [CI] | paper % [CI] | verdict |', '|---|---|---|---|---|---|---|']
            for k, r in rows.items():
                v = 'drone better' if r['delta_ci'][0] > 0 else ('front better' if r['delta_ci'][1] < 0 else 'no reliable difference')
                L.append(f"| {k} | {r['n']} | {fmt(r['uav'])} | {fmt(r['ugv'])} | {fmt(r['delta'])} [{fmt(r['delta_ci'][0])}, {fmt(r['delta_ci'][1])}] | "
                         f"{r['pct']:+.1f} % [{r['pct_ci'][0]:+.1f}, {r['pct_ci'][1]:+.1f}] | {v} |")
            L.append('')
    # Fig 3: distance
    dist = defaultdict(lambda: ([], []))
    for f in glob.glob(str(O / 'fig3_front_all_Mz' / 'fold_*' / 'resnet18_s*_ev' / 'views_predictions.json')):
        for r in json.load(open(f)):
            dd = r.get('distance_m', r.get('camera_distance_m'))
            if dd is not None:
                k = int(np.floor(dd)); dist[k][0].append(r['resnet18']); dist[k][1].append(r['target'])
    d3 = {k: dict(n=len(v[0]), rmse=float(np.sqrt(np.mean((np.array(v[0]) - np.array(v[1])) ** 2)))) for k, v in sorted(dist.items()) if len(v[0]) >= 30}
    uav_mz = res['Mz|resnet18']['whole']['uav']
    L += ['## Fig. 3 — front camera, Mz, ResNet18 trained on all distances (1 seed): RMSE per camera-distance bin', '',
          '| distance (m) | n views | RMSE |', '|---|---|---|'] + [f'| {k}–{k + 1} | {v["n"]} | {v["rmse"]:.3f} |' for k, v in d3.items()] + \
         [f'', f'Drone (UAV) RMSE on the same patches, for reference: {uav_mz:.3f}.', '']
    # Fig 4: blur
    d4 = {}
    for dd in sorted(glob.glob(str(O / 'fig4_blur_Mz' / 'd*'))):
        sm = Path(dd) / 'summary.json'
        if sm.exists():
            j = json.load(open(sm)); val = j['models']['resnet18']['rmse_mean_over_seeds']
            d4[int(Path(dd).name[1:])] = val
    L += ['## Fig. 4 — drone patches blurred to simulate front-camera distance, Mz, ResNet18 (1 seed)', '',
          '| simulated distance (m) | RMSE |', '|---|---|'] + [f'| {k} | {v:.3f} |' if v is not None else f'| {k} | n/a |' for k, v in d4.items()] + ['']
    json.dump(dict(table1=res, fig3=d3, fig4=d4), open(O / 'table1.json', 'w'), indent=1)
    (O / 'TABLE1.md').write_text('\n'.join(L))
    # figures
    fig, axs = plt.subplots(1, 3, figsize=(13, 4.2))
    for ax, (metric, unit) in zip(axs, (('Mz', 'Mz'), ('Momega', 'rad/s'), ('E_motor_J', 'J'))):
        rows = res[f'{metric}|resnet18']; ks = [k for k in ['whole'] + SURF if k in rows]; x = np.arange(len(ks))
        ax.bar(x - 0.2, [rows[k]['uav'] for k in ks], 0.38, color=UAV, edgecolor=BG, linewidth=1.5, label='Drone (UAV)')
        ax.bar(x + 0.2, [rows[k]['ugv'] for k in ks], 0.38, color=UGV, edgecolor=BG, linewidth=1.5, label='Front camera (UGV)')
        ax.set_xticks(x); ax.set_xticklabels([k.replace('_', '\n') for k in ks], fontsize=8); ax.set_ylabel(f'RMSE ({unit})'); ax.grid(axis='x', visible=False)
        ax.set_title(f'{ {"Mz": "Vibration Mz", "Momega": "Bumpiness Mω", "E_motor_J": "Energy Mp"}[metric]} — ResNet18', loc='left', fontsize=11)
    axs[0].legend(frameon=False, fontsize=9, loc='upper left')
    fig.suptitle('Table I on real Jackal data: drone vs front camera, same patches (lower is better)', x=0.01, ha='left', fontsize=12, color=INK)
    fig.tight_layout(); fig.savefig(O / 'fig_table1.png', dpi=160); plt.close(fig)
    fig, axs = plt.subplots(1, 2, figsize=(11, 4))
    k3 = list(d3); axs[0].plot([k + 0.5 for k in k3], [d3[k]['rmse'] for k in k3], color=UGV, marker='o', markersize=8, linewidth=2, label='Front camera (UGV)')
    axs[0].axhline(uav_mz, color=UAV, linewidth=2, linestyle='--', label='Drone (UAV)'); axs[0].set_xlabel('distance from front camera (m)')
    axs[0].set_ylabel('RMSE (Mz)'); axs[0].legend(frameon=False); axs[0].set_title('Fig. 3: error vs distance', loc='left', fontsize=11)
    k4 = [k for k, v in d4.items() if v is not None]
    axs[1].plot(k4, [d4[k] for k in k4], color=UAV, marker='o', markersize=8, linewidth=2)
    axs[1].set_xlabel('simulated distance blur (m)'); axs[1].set_ylabel('RMSE (Mz)'); axs[1].set_title('Fig. 4: blurring drone patches', loc='left', fontsize=11)
    fig.tight_layout(); fig.savefig(O / 'fig3_fig4.png', dpi=160); plt.close(fig)
    print('\n'.join(L))


if __name__ == '__main__':
    main()

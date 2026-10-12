#!/usr/bin/env python3
"""Figures for results/20260926_positive_control_eval (workstream E). Run with .venv-terrain/bin/python.

  pc_figures.py labels     OUT.png --dataset NAME [--dataset NAME2] --layout L.json [--layout L2.json]
  pc_figures.py registration OUT.png --registration REG.json [--example-frame PNG]
  pc_figures.py forest     OUT.png --report LABEL=EVAL_DIR/report.json [...]
  pc_figures.py scatter    OUT.png --report EVAL_DIR/report.json --eval-dir EVAL_DIR --dataset NAME

Every number plotted is read from files written by the evaluation scripts; nothing is
typed in by hand. Figures are saved at a DPI that keeps them under 500 KB.
"""

if __package__:
    from .field.output_safety import guard_outputs, add_overwrite_argument
else:
    try:
        from field.output_safety import guard_outputs, add_overwrite_argument
    except ModuleNotFoundError:  # file-based test imports from the repository root
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument
import argparse
import importlib.util
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
COL = {'smooth': '#4c9be8', 'fine_gravel': '#e8a33c', 'coarse_rock': '#b8322b', 'boundary': '#999999',
       'none': '#cccccc'}
MODEL_COL = {'oracle': 'black', 'position': '#7f7f7f', 'resnet18': '#1f77b4', 'dinov2': '#2ca02c', 'dinov3': '#9467bd',
             'colour ridge': '#ff7f0e'}


def save(fig, out):
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=110, bbox_inches='tight')
    plt.close(fig)
    kb = out.stat().st_size / 1024
    print(f'wrote {out} ({kb:.0f} KB)')
    if kb > 500:
        print('WARNING: figure exceeds 500 KB')


def fig_labels(a):
    fig, axes = plt.subplots(1, len(a.dataset), figsize=(6.5 * len(a.dataset), 4), squeeze=False)
    for ax, name, lay in zip(axes[0], a.dataset, a.layout):
        lab = json.loads((ROOT / 'datasets' / name / 'surface_labels.json').read_text())['labels']
        d = json.loads((ROOT / 'datasets' / name / 'dataset' / 'dataset.json').read_text())
        layout = json.loads(Path(lay).read_text())
        for st in layout['strips']:
            ns = [p[0] for p in st['polygon_ne_m']]
            ax.axvspan(min(ns), max(ns), color=COL.get(st['surface'], '#eee'), alpha=0.15)
            ax.text((min(ns) + max(ns)) / 2, 0.98, st['surface'], transform=ax.get_xaxis_transform(),
                    ha='center', va='top', fontsize=8)
        for s in d['samples']:
            north = s['xy_yaw'][1]
            heading_north = abs(((s['xy_yaw'][2] - np.pi / 2 + np.pi) % (2 * np.pi)) - np.pi) < np.pi / 2
            ax.scatter(north, s['Mz'], s=12, marker='^' if heading_north else 'v',
                       color=COL[lab[s['patch_id']]['surface']], alpha=0.8, edgecolors='none')
        ax.set_xlabel('patch centre north (m)'); ax.set_ylabel('Mz (label)')
        ax.set_title(f'{name}: {len(d["samples"])} samples (^ north, v south)', fontsize=9)
    save(fig, a.out)


def fig_registration(a):
    reg = json.loads(Path(a.registration).read_text())
    frames = {}
    for s in reg['samples']:
        if s['detected']:
            frames[(s['run_id'], s['image_t'])] = s
    tl = np.array([f['drone_tilt_deg'] for f in frames.values()])
    err = np.array([f['frame_err_m'] for f in frames.values()])
    inp = {(s['run_id'], s['image_t']) for s in reg['samples'] if s.get('husky_in_patch')}
    fig, axes = plt.subplots(1, 2 if a.example_frame else 1, figsize=(11 if a.example_frame else 5.5, 4.2),
                             squeeze=False)
    ax = axes[0][0]
    m = np.array([k in inp for k in frames])
    ax.scatter(tl[~m], err[~m], s=12, color='#1f77b4', label='patch source frames')
    ax.scatter(tl[m], err[m], s=22, color='#d62728', label='Husky visible inside a patch cut from it')
    x = np.linspace(0, max(tl.max(), 1), 50)
    ax.plot(x, 20 * np.tan(np.radians(x)), 'k--', lw=1, label='20 m x tan(tilt)')
    ax.set_xlabel('drone tilt at nearest pose (deg)'); ax.set_ylabel('fiducial error (m)')
    ax.set_title(f"{reg['summary']['dataset']}: median {reg['summary']['frame_err_m']['median']:.2f} m, "
                 f"p95 {reg['summary']['frame_err_m']['p95']:.2f} m", fontsize=9)
    ax.legend(fontsize=7)
    if a.example_frame:
        from PIL import Image
        axes[0][1].imshow(Image.open(a.example_frame)); axes[0][1].axis('off')
        axes[0][1].set_title('example (tt_run01, t = 8.21 s): Husky visible at the patch (blue) edge;\n'
                             'red circle = Husky pose projected with the level-flight homography', fontsize=8)
    save(fig, a.out)


def fig_forest(a):
    reps = [(lab, json.loads(Path(p).read_text())) for lab, p in (r.split('=', 1) for r in a.report)]
    models = ['oracle', 'position', 'resnet18', 'dinov2', 'dinov3', 'colour ridge']
    fig, ax = plt.subplots(figsize=(7.5, 0.55 * len(reps) * len(models) / 2 + 1.5))
    y, ticks, labels = 0, [], []
    for lab, rep in reps:
        for m in models:
            if m not in rep['overall']:
                continue
            o = rep['overall'][m]
            ax.errorbar(o['d_rmse'], y, xerr=[[o['d_rmse'] - o['d_rmse_ci'][0]], [o['d_rmse_ci'][1] - o['d_rmse']]],
                        fmt='o', color=MODEL_COL[m], ms=4, capsize=2)
            ticks.append(y); labels.append(f'{lab}: {m}')
            y -= 1
        y -= 0.8
    ax.axvline(0, color='k', lw=0.8)
    ax.set_yticks(ticks); ax.set_yticklabels(labels, fontsize=7)
    ax.set_xlabel('RMSE - constant (95% cluster-bootstrap CI); left of 0 = better than constant')
    save(fig, a.out)


def fig_scatter(a):
    _spec = importlib.util.spec_from_file_location('bootstrap_eval', ROOT / 'scripts' / 'bootstrap_eval.py')
    be = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(be)
    d = json.loads((ROOT / 'datasets' / a.dataset / 'dataset' / 'dataset.json').read_text())
    lab = json.loads((ROOT / 'datasets' / a.dataset / 'surface_labels.json').read_text())['labels']
    rows = be.collect(Path(a.eval_dir), {s['patch_id']: s['run_id'] for s in d['samples']})
    models = [m for m in ('resnet18', 'dinov2', 'dinov3', 'colour ridge') if all(m in r for r in rows.values())]
    fig, axes = plt.subplots(1, len(models), figsize=(3.3 * len(models), 3.3), squeeze=False)
    lim = [0, max(r['target'] for r in rows.values()) * 1.05]
    for ax, m in zip(axes[0], models):
        for pid, r in rows.items():
            ax.scatter(r['target'], r[m], s=8, color=COL[lab[pid]['surface']], alpha=0.8, edgecolors='none')
        lo = min(0.0, min(r[m] for r in rows.values()) * 1.05)   # show negative predictions too
        ax.plot(lim, lim, 'k--', lw=0.8); ax.set_xlim(lim); ax.set_ylim([lo, max(lim[1], max(r[m] for r in rows.values()) * 1.05)])
        ax.axhline(0, color='#ccc', lw=0.6)
        ax.set_title(m, fontsize=9); ax.set_xlabel('Mz actual')
    axes[0][0].set_ylabel('Mz predicted (seed mean)')
    for s, c in COL.items():
        if s != 'none':
            axes[0][-1].scatter([], [], s=10, color=c, label=s)
    axes[0][-1].legend(fontsize=7, loc='upper left')
    if a.title:
        fig.suptitle(a.title, fontsize=9)
    save(fig, a.out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('kind', choices=['labels', 'registration', 'forest', 'scatter'])
    ap.add_argument('out', type=Path)
    ap.add_argument('--dataset', action='append', default=[])
    ap.add_argument('--layout', action='append', default=[])
    ap.add_argument('--registration')
    ap.add_argument('--example-frame')
    ap.add_argument('--report', action='append', default=[])
    ap.add_argument('--eval-dir')
    ap.add_argument('--title', default='')
    add_overwrite_argument(ap)
    a = ap.parse_args()
    guard_outputs([a.out], overwrite=a.overwrite)
    if a.kind == 'scatter':
        a.dataset = a.dataset[0]
    {'labels': fig_labels, 'registration': fig_registration, 'forest': fig_forest, 'scatter': fig_scatter}[a.kind](a)


if __name__ == '__main__':
    sys.exit(main())

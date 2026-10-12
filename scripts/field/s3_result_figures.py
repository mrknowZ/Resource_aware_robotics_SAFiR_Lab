#!/usr/bin/env python3
"""Scores table + figures for the REAL session-3 drone-patch results (v3, PROTOCOL.md Addendum B). Read-only on results.

Scores per predictor (out-of-fold, seed-averaged, original units), with 95 % cluster-bootstrap CIs over blocks:
  RMSE, MAE, R² (1 − SSE/SST on the tested samples), Pearson r, Spearman ρ,
  and a DERIVED binary task "rough patch" = label above the median of the tested labels; predicted rough = prediction
  above that same median → precision, recall, F1, accuracy. (The models are regressors; F1 is reported only for this
  stated threshold.)
Figures (PNG, light surface): RMSE with CIs; predicted vs measured; per-surface RMSE; new-field test; verification.
Run with .venv-terrain/bin/python (matplotlib). Usage: s3_result_figures.py OUT_DIR
"""

if __package__:
    from .output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
else:
    try:
        from output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
    except ModuleNotFoundError:  # importlib file-based loading from repository tests
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
import csv
import glob
import json
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
R = ROOT / 'results/20261008_jackal_s3_drone_patches'
DS = ROOT / 'datasets/20261010_jackal_s3_drone_v3/dataset.json'
VER = ROOT / 'results/20261009_s3_verification'
COL = {'resnet18': '#2a78d6', 'dinov2': '#eb6834', 'dinov3': '#1baf7a', 'constant': '#8a8984', 'oracle': '#4f4e4a'}
NAME = {'resnet18': 'ResNet18', 'dinov2': 'DINOv2', 'dinov3': 'DINOv3', 'constant': 'Constant (mean)', 'oracle': 'Surface oracle'}
SURF = {'asphalt': '#2a78d6', 'concrete': '#eb6834', 'grass': '#1baf7a', 'gravel_packed': '#eda100', 'gravel_loose': '#e87ba4'}
INK, INK2, GRID, BG = '#1a1a19', '#5f5e59', '#e6e5e0', '#fcfcfb'
plt.rcParams.update({'font.size': 10, 'axes.edgecolor': GRID, 'axes.labelcolor': INK2, 'xtick.color': INK2,
                     'ytick.color': INK2, 'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.8,
                     'axes.axisbelow': True, 'figure.facecolor': BG, 'axes.facecolor': BG, 'savefig.facecolor': BG,
                     'axes.spines.top': False, 'axes.spines.right': False, 'axes.titlecolor': INK})
S = {s['patch_id']: s for s in json.load(open(DS))['samples']}
FALLBACK = {'transition', 'unannotated', ''}


def load(run, metric):
    preds = defaultdict(lambda: defaultdict(list)); const = {}; fold = {}
    for f in glob.glob(str(R / run / 'fold_*' / '*_ev' / 'predictions.json')):
        m = Path(f).parent.name.rsplit('_s', 1)[0]; fo = Path(f).parent.parent.name
        for r in json.load(open(f)):
            preds[r['patch_id']][m].append(r[m]); const[r['patch_id']] = r['constant']; fold[r['patch_id']] = fo
    ids = sorted(preds)
    y = np.array([S[i][metric] for i in ids]); blk = np.array([S[i]['run_id'] for i in ids])
    sf = np.array([S[i]['terrain'] for i in ids]); fo = np.array([fold[i] for i in ids])
    P = {m: np.array([np.mean(preds[i][m]) for i in ids]) for m in ('resnet18', 'dinov2', 'dinov3')}
    P['constant'] = np.array([const[i] for i in ids])
    allS = list(S.values()); ya = np.array([s[metric] for s in allS]); sa = np.array([s['terrain'] for s in allS])
    pa = np.array([s['patch_id'] for s in allS]); orc = P['constant'].copy()
    for f_ in np.unique(fo):
        te = fo == f_; tr = ~np.isin(pa, np.array(ids)[te])
        means = {t: ya[tr & (sa == t)].mean() for t in np.unique(sa[tr]) if t not in FALLBACK}
        for k in np.flatnonzero(te):
            if sf[k] in means:
                orc[k] = means[sf[k]]
    P['oracle'] = orc
    return y, P, blk, sf


def rank(v):
    return np.argsort(np.argsort(v)).astype(float)


def scores(y, p, thr):
    e = p - y; sst = ((y - y.mean()) ** 2).sum()
    out = dict(RMSE=float(np.sqrt(np.mean(e ** 2))), MAE=float(np.mean(np.abs(e))), R2=float(1 - (e ** 2).sum() / sst),
               Pearson=float(np.corrcoef(p, y)[0, 1]) if np.ptp(p) > 0 else np.nan,
               Spearman=float(np.corrcoef(rank(p), rank(y))[0, 1]) if np.ptp(p) > 0 else np.nan)
    yt, yp = y > thr, p > thr; tp = (yt & yp).sum(); fp = (~yt & yp).sum(); fn = (yt & ~yp).sum()
    prec = tp / (tp + fp) if tp + fp else np.nan; rec = tp / (tp + fn) if tp + fn else np.nan
    out.update(Precision=float(prec), Recall=float(rec),
               F1=float(2 * prec * rec / (prec + rec)) if tp else 0.0, Accuracy=float((yt == yp).mean()))
    return out


def boot(y, P, blk, nb=2000, seed=0):
    rng = np.random.default_rng(seed); ub = np.unique(blk); mem = {b: np.flatnonzero(blk == b) for b in ub}
    thr = float(np.median(y)); res = {m: defaultdict(list) for m in P}
    for _ in range(nb):
        idx = np.concatenate([mem[b] for b in rng.choice(ub, len(ub))])
        if np.ptp(y[idx]) == 0:
            continue
        for m, p in P.items():
            for k, v in scores(y[idx], p[idx], thr).items():
                res[m][k].append(v)
    point = {m: scores(y, p, thr) for m, p in P.items()}
    ci = {m: {k: (float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5))) for k, v in d.items()} for m, d in res.items()}
    return point, ci, thr


def bar_rmse(ax, point, ci, title, unit):
    order = ['constant', 'oracle', 'resnet18', 'dinov2', 'dinov3']
    for i, m in enumerate(order):
        v = point[m]['RMSE']; lo, hi = ci[m]['RMSE']
        ax.bar(i, v, width=0.62, color=COL[m], edgecolor=BG, linewidth=2)
        ax.errorbar(i, v, yerr=[[v - lo], [hi - v]], color=INK, capsize=4, linewidth=1.2)
        ax.text(i, hi + 0.004 * max(1, v / 0.05), f'{v:.3f}', ha='center', va='bottom', fontsize=9, color=INK)
    ax.set_xticks(range(len(order))); ax.set_xticklabels([NAME[m] for m in order], rotation=20, ha='right')
    ax.set_ylabel(f'RMSE ({unit}), lower is better'); ax.set_title(title, loc='left', fontsize=11); ax.grid(axis='x', visible=False)
    ax.set_ylim(0, max(ci[m]['RMSE'][1] for m in order) * 1.18)


def main():
    overwrite = consume_overwrite_flag()
    guard_outputs([sys.argv[1]], overwrite=overwrite)
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    allscores = {}
    data = {}
    for metric, unit in (('Mz', 'Mz'), ('Momega', 'rad/s')):
        for test, run in (('area folds (5 × 20 m blocks)', f'v3_blocks_{metric}'), ('new field (train R1 → test R2 grass)', f'v3_r1_to_r2_{metric}')):
            y, P, blk, sf = load(run, metric)
            point, ci, thr = boot(y, P, blk)
            allscores[f'{metric} | {test}'] = dict(n=len(y), blocks=int(len(np.unique(blk))), rough_threshold=thr,
                                                  scores={m: {k: dict(value=point[m][k], ci95=ci[m][k]) for k in point[m]} for m in P})
            data[(metric, test)] = (y, P, sf, point, ci)
    json.dump(allscores, open(out / 'scores.json', 'w'), indent=1)
    # markdown table
    L = ['# Scores — REAL Jackal drone patches, verified v3 (952 patches), out-of-fold', '',
         'Each cell: value [95 % CI, cluster bootstrap over spatial blocks]. R² = 1 − SSE/SST on the tested samples.',
         'F1 / precision / recall / accuracy are for a DERIVED task "rough patch" = label above the median of the tested '
         'labels (the models are regressors).', '']
    for key, d in allscores.items():
        L += [f'## {key} — n = {d["n"]}, {d["blocks"]} blocks, rough threshold = {d["rough_threshold"]:.3f}', '',
              '| predictor | RMSE | MAE | R² | Spearman ρ | Pearson r | F1 | Precision | Recall | Accuracy |',
              '|---|---|---|---|---|---|---|---|---|---|']
        for m in ('constant', 'oracle', 'resnet18', 'dinov2', 'dinov3'):
            sc = d['scores'][m]
            f = lambda k, p=3: (f"{sc[k]['value']:.{p}f} [{sc[k]['ci95'][0]:.{p}f}, {sc[k]['ci95'][1]:.{p}f}]"
                                if np.isfinite(sc[k]['value']) else 'n/a')
            L.append(f"| {NAME[m]} | {f('RMSE', 4 if 'Momega' in key else 3)} | {f('MAE', 4 if 'Momega' in key else 3)} | {f('R2', 2)} | "
                     f"{f('Spearman', 2)} | {f('Pearson', 2)} | {f('F1', 2)} | {f('Precision', 2)} | {f('Recall', 2)} | {f('Accuracy', 2)} |")
        L.append('')
    (out / 'SCORES.md').write_text('\n'.join(L))
    # Fig 1: RMSE bars, area folds and new field, Mz and Momega (2 x 2, each its own y-scale)
    fig, axs = plt.subplots(2, 2, figsize=(11, 8.2))
    for r, (metric, unit) in enumerate((('Mz', 'Mz'), ('Momega', 'rad/s'))):
        for c, test in enumerate(('area folds (5 × 20 m blocks)', 'new field (train R1 → test R2 grass)')):
            y, P, sf, point, ci = data[(metric, test)]
            bar_rmse(axs[r, c], point, ci, f'{"Vibration Mz" if metric == "Mz" else "Bumpiness Mω"} — {test}', unit)
    fig.suptitle('Prediction error with 95 % intervals (real Jackal data, verified v3)', x=0.01, ha='left', fontsize=13, color=INK)
    fig.tight_layout(); fig.savefig(out / 'fig1_rmse.png', dpi=160); plt.close(fig)
    # Fig 2: predicted vs measured (area folds) — ResNet18 vs surface oracle, coloured by surface
    for metric in ('Mz', 'Momega'):
        y, P, sf, point, ci = data[(metric, 'area folds (5 × 20 m blocks)')]
        fig, axs = plt.subplots(1, 2, figsize=(11, 5), sharex=True, sharey=True)
        lo, hi = np.percentile(np.r_[y, P['resnet18']], [0.5, 99.5])
        for ax, m in zip(axs, ('resnet18', 'oracle')):
            for s, c in SURF.items():
                k = sf == s
                ax.scatter(y[k], P[m][k], s=14, color=c, alpha=0.75, edgecolors=BG, linewidths=0.4, label=s.replace('_', ' '))
            k = ~np.isin(sf, list(SURF)); ax.scatter(y[k], P[m][k], s=14, color='#b5b4ad', alpha=0.7, edgecolors=BG, linewidths=0.4, label='transition')
            ax.plot([lo, hi], [lo, hi], color=INK2, linewidth=1, linestyle='--')
            ax.set_xlim(lo, hi); ax.set_ylim(lo, hi); ax.set_xlabel(f'measured {metric}'); ax.set_aspect('equal')
            ax.set_title(f'{NAME[m]}: RMSE {point[m]["RMSE"]:.3f}, Spearman {point[m]["Spearman"]:.2f}', loc='left', fontsize=11)
        axs[0].set_ylabel(f'predicted {metric} (out of fold)'); axs[1].legend(frameon=False, fontsize=8, loc='upper left')
        fig.suptitle(f'Predicted vs measured {"vibration" if metric == "Mz" else "bumpiness"} — model vs knowing only the surface type',
                     x=0.01, ha='left', fontsize=12, color=INK)
        fig.tight_layout(); fig.savefig(out / f'fig2_pred_vs_measured_{metric}.png', dpi=160); plt.close(fig)
    # Fig 3: per-surface RMSE (area folds, Mz)
    for metric in ('Mz', 'Momega'):
        y, P, sf, point, ci = data[(metric, 'area folds (5 × 20 m blocks)')]
        surfs = list(SURF); order = ['constant', 'oracle', 'resnet18', 'dinov2', 'dinov3']
        fig, ax = plt.subplots(figsize=(11, 4.6)); w = 0.16
        for j, m in enumerate(order):
            vals = [np.sqrt(np.mean((P[m][sf == s] - y[sf == s]) ** 2)) for s in surfs]
            ax.bar(np.arange(len(surfs)) + (j - 2) * (w + 0.01), vals, width=w, color=COL[m], edgecolor=BG, linewidth=1.5, label=NAME[m])
        ax.set_xticks(range(len(surfs))); ax.set_xticklabels([f'{s.replace("_", " ")}\n(n={int((sf == s).sum())})' for s in surfs])
        ax.set_ylabel(f'RMSE ({metric})'); ax.grid(axis='x', visible=False); ax.legend(frameon=False, ncol=5, loc='upper left', fontsize=9)
        ax.set_title(f'Error per surface — {"vibration Mz" if metric == "Mz" else "bumpiness Mω"} (area folds)', loc='left', fontsize=12)
        fig.tight_layout(); fig.savefig(out / f'fig3_per_surface_{metric}.png', dpi=160); plt.close(fig)
    # Fig 4: measured label distribution per surface (shows within-surface spread)
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.4))
    for ax, metric in zip(axs, ('Mz', 'Momega')):
        y, P, sf, point, ci = data[(metric, 'area folds (5 × 20 m blocks)')]
        surfs = list(SURF)
        bp = ax.boxplot([y[sf == s] for s in surfs], patch_artist=True, widths=0.55, medianprops=dict(color=INK, linewidth=1.5),
                        whiskerprops=dict(color=INK2), capprops=dict(color=INK2), flierprops=dict(marker='o', markersize=3, markerfacecolor=INK2, markeredgecolor='none'))
        for b, s in zip(bp['boxes'], surfs):
            b.set_facecolor(SURF[s]); b.set_alpha(0.8); b.set_edgecolor(BG)
        ax.set_xticks(range(1, len(surfs) + 1)); ax.set_xticklabels([s.replace('_', '\n') for s in surfs])
        ax.set_ylabel(f'measured {metric}'); ax.grid(axis='x', visible=False)
        ax.set_title(f'Measured {"vibration" if metric == "Mz" else "bumpiness"} by surface', loc='left', fontsize=11)
    fig.suptitle('Readings differ between surfaces, but vary widely within each surface', x=0.01, ha='left', fontsize=12, color=INK)
    fig.tight_layout(); fig.savefig(out / 'fig4_labels_by_surface.png', dpi=160); plt.close(fig)
    # Fig 5: verification — per-frame robot position error vs odometry
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2))
    for ax, (vid, name) in zip(axs, (('0016', 'video 1 (R1)'), ('0022', 'video 2 (R2)'))):
        pe = np.array([float(r['pos_err_m']) for r in csv.DictReader(open(VER / f'track_check_{vid}_all.csv')) if r['pos_err_m'] not in ('nan', '')])
        ax.hist(np.clip(pe * 100, 0, 20), bins=np.arange(0, 20.5, 0.5), color='#2a78d6', edgecolor=BG, linewidth=1)
        md = np.median(pe) * 100; ax.axvline(md, color=INK, linewidth=1.2, linestyle='--')
        ax.text(md + 0.4, ax.get_ylim()[1] * 0.9, f'median {md:.1f} cm', color=INK, fontsize=9)
        ax.set_xlabel('robot position error vs odometry (cm, clipped at 20)'); ax.set_ylabel('frames'); ax.grid(axis='x', visible=False)
        ax.set_title(f'{name}: {len(pe):,} frames checked', loc='left', fontsize=11)
    fig.suptitle('Verification: the robot in every drone frame is where its odometry says', x=0.01, ha='left', fontsize=12, color=INK)
    fig.tight_layout(); fig.savefig(out / 'fig5_verification_frames.png', dpi=160); plt.close(fig)
    print((out / 'SCORES.md').read_text())


if __name__ == '__main__':
    main()

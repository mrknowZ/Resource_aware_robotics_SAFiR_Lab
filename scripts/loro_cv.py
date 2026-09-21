#!/usr/bin/env python3
"""Leave-one-run-out cross-validation over aerial terrain datasets.

Why: a single site-holdout split leaves 20-40 test samples, and the seed-to-seed
spread of Spearman rho on that split is as large as the differences between the
models being compared. Any ranking read off one split is noise. Rotating the
held-out run puts every sample in a test fold exactly once, so rho is computed
over the whole dataset rather than one slice, and each model sees every site.

Splits stay RUN-LEVEL, which is the point of the site holdout: no run ever
appears in both train and test of the same fold.

Emits per-fold and pooled metrics. Pooled rho is computed over the concatenated
out-of-fold predictions, which is the number to quote.
"""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

MODELS = {'resnet18': 'ml.traversability.baseline',
          'dinov2': 'ml.dinov2.regressor',
          'dinov3': 'ml.dinov3.regressor'}


def spearman(x, y):
    def rank(v):
        v = np.asarray(v, float)
        o = np.argsort(v, kind='mergesort')
        r = np.empty(len(v)); r[o] = np.arange(len(v), dtype=float)
        _, inv, cnt = np.unique(v, return_inverse=True, return_counts=True)
        su = np.zeros(len(cnt)); np.add.at(su, inv, r)
        return (su / cnt)[inv]
    a, b = rank(x), rank(y)
    a -= a.mean(); b -= b.mean()
    d = np.sqrt((a * a).sum() * (b * b).sum())
    return float((a * b).sum() / d) if d > 0 else 0.0


def write_fold(src_dir, dst_dir, test_run, val_run):
    """Copy the dataset, reassigning splits so test_run is held out."""
    if dst_dir.exists():
        shutil.rmtree(dst_dir)
    dst_dir.mkdir(parents=True)
    # The trainers deliberately refuse any patch that resolves outside the
    # dataset directory (ml/traversability/baseline.py: "self.base not in
    # path.parents"), so the patches must be copied, not symlinked. They are
    # 64x64 PNGs -- well under a megabyte per fold.
    shutil.copytree(src_dir / 'patches', dst_dir / 'patches')
    d = json.loads((src_dir / 'dataset.json').read_text())
    for s in d['samples']:
        s['split'] = ('test' if s['run_id'] == test_run
                      else 'val' if s['run_id'] == val_run else 'train')
    d['split_counts'] = {k: sum(s['split'] == k for s in d['samples'])
                         for k in ('train', 'val', 'test')}
    d['adaptations'] = d.get('adaptations', []) + [f'LORO fold: test={test_run}']
    (dst_dir / 'dataset.json').write_text(json.dumps(d, indent=2))
    return d['split_counts']


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('dataset', help='path to dataset.json')
    ap.add_argument('workdir')
    ap.add_argument('--metric', default='Mz')
    ap.add_argument('--epochs', type=int, default=40)
    ap.add_argument('--seeds', type=int, nargs='+', default=[0])
    ap.add_argument('--device', default='cuda')
    ap.add_argument('--models', nargs='+', default=list(MODELS))
    ap.add_argument('--ridge', action='store_true', help='also run the colour ridge')
    args = ap.parse_args()

    src = Path(args.dataset).resolve()
    src_dir = src.parent
    work = Path(args.workdir).resolve()
    work.mkdir(parents=True, exist_ok=True)
    data = json.loads(src.read_text())
    runs = sorted({s['run_id'] for s in data['samples']})
    if len(runs) < 3:
        raise SystemExit('need at least 3 runs for leave-one-run-out')
    print(f'{len(data["samples"])} samples over {len(runs)} runs -> {len(runs)} folds')

    pooled = {m: {s: {'pred': [], 'act': []} for s in args.seeds} for m in args.models}
    if args.ridge:
        pooled['colour ridge'] = {args.seeds[0]: {'pred': [], 'act': []}}
    per_fold = []

    for i, test_run in enumerate(runs):
        val_run = runs[(i + 1) % len(runs)]
        fold = work / f'fold_{i}_{test_run}'
        counts = write_fold(src_dir, fold, test_run, val_run)
        if counts['test'] == 0 or counts['train'] == 0:
            print(f'  fold {i} ({test_run}): empty split, skipped'); continue
        row = {'fold': i, 'test_run': test_run, 'counts': counts}
        ds = fold / 'dataset.json'

        if args.ridge:
            out = fold / 'ridge.json'
            r = subprocess.run([sys.executable, 'scripts/colour_ridge_baseline.py',
                                str(ds), str(out), '--metric', args.metric],
                               capture_output=True, text=True)
            if out.exists():
                rj = json.loads(out.read_text())
                row['colour ridge'] = rj['ridge']['spearman']
                # rebuild per-sample predictions for pooling
                pooled['colour ridge'][args.seeds[0]]['pred'] += rj.get('_pred', [])
                pooled['colour ridge'][args.seeds[0]]['act'] += rj.get('_act', [])
            else:
                row['colour ridge'] = float('nan')

        for name in args.models:
            mod = MODELS[name]
            rhos = []
            for seed in args.seeds:
                tr, ev = fold / f'{name}_s{seed}_tr', fold / f'{name}_s{seed}_ev'
                subprocess.run([sys.executable, '-m', mod, 'train', str(ds), str(tr),
                                '--metric', args.metric, '--epochs', str(args.epochs),
                                '--seed', str(seed), '--device', args.device],
                               capture_output=True, text=True)
                subprocess.run([sys.executable, '-m', mod, 'evaluate', str(ds), str(ev),
                                '--metric', args.metric, '--checkpoint', str(tr / 'best.pt'),
                                '--device', args.device], capture_output=True, text=True)
                pf = ev / 'predictions.json'
                if not pf.exists():
                    rhos.append(float('nan')); continue
                rec = json.loads(pf.read_text())
                key = name if name in rec[0] else [k for k in rec[0]
                                                   if k not in ('patch_id', 'site_id',
                                                                'terrain', 'target',
                                                                'constant')][0]
                p = [r[key] for r in rec]; a = [r['target'] for r in rec]
                pooled[name][seed]['pred'] += p
                pooled[name][seed]['act'] += a
                rhos.append(spearman(p, a))
            row[name] = float(np.nanmean(rhos))
        per_fold.append(row)
        print(f'  fold {i} ({test_run}, test n={counts["test"]}): '
              + '  '.join(f'{k}={row[k]:+.3f}' for k in row
                          if k not in ('fold', 'test_run', 'counts')))

    print('\nPOOLED out-of-fold (every sample tested exactly once):')
    print(f'{"model":<16}{"rho":>9}{"n":>7}{"RMSE":>10}{"MAE":>9}')
    summary = {}
    for name, seeds in pooled.items():
        rs, rmses, maes, n = [], [], [], 0
        for seed, d in seeds.items():
            if not d['pred']:
                continue
            p, a = np.array(d['pred']), np.array(d['act'])
            rs.append(spearman(p, a))
            rmses.append(float(np.sqrt(np.mean((p - a) ** 2))))
            maes.append(float(np.mean(np.abs(p - a))))
            n = len(p)
        if not rs:
            continue
        summary[name] = {'spearman': float(np.mean(rs)), 'spearman_std': float(np.std(rs)),
                         'rmse': float(np.mean(rmses)), 'mae': float(np.mean(maes)), 'n': n}
        print(f'{name:<16}{np.mean(rs):>+9.3f}{n:>7}{np.mean(rmses):>10.4f}{np.mean(maes):>9.4f}')

    (work / 'loro_summary.json').write_text(json.dumps(
        {'dataset': str(src), 'runs': runs, 'per_fold': per_fold,
         'pooled': summary, 'seeds': args.seeds, 'epochs': args.epochs}, indent=2))
    print(f'\nwrote {work}/loro_summary.json')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

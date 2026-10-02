#!/usr/bin/env python3
"""Run-level cross-validation with complete prediction coverage and failure checks.

Each run is held out once; the next sorted run is validation. Existing site,
image and patch split guards still apply: this is not automatically site holdout.
Pooled metrics describe this dataset, not statistical significance or model skill.
A fresh output directory, subprocess logs and a frozen protocol are required.
"""
import argparse
import json
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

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
    dst_dir.mkdir(parents=True, exist_ok=False)
    # The trainers deliberately refuse any patch that resolves outside the
    # dataset directory (ml/traversability/baseline.py: "self.base not in
    # path.parents"), so the patches must be copied, not symlinked. They are
    # 64x64 PNGs -- well under a megabyte per fold.
    shutil.copytree(src_dir / 'patches', dst_dir / 'patches')
    d = json.loads((src_dir / 'dataset.json').read_text())
    for s in d['samples']:
        s['split'] = ('test' if s['run_id'] == test_run
                      else 'val' if s['run_id'] == val_run else 'train')
    from ml.aerial_features.pipeline import validate_splits
    validate_splits(d['samples'])
    d['split_counts'] = {k: sum(s['split'] == k for s in d['samples'])
                         for k in ('train', 'val', 'test')}
    d['adaptations'] = d.get('adaptations', []) + [f'LORO fold: test={test_run}']
    (dst_dir / 'dataset.json').write_text(json.dumps(d, indent=2))
    return d['split_counts']



def run_checked(command, log_path):
    """Preserve subprocess evidence; a failed fold can never become a result."""
    with log_path.open('w') as log:
        completed = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, cwd=ROOT)
    if completed.returncode:
        raise RuntimeError(f'command failed ({completed.returncode}); see {log_path}')


def validate_predictions(records, expected, key, metric):
    """Require exact test membership, finite values and unchanged targets."""
    ids = [r['patch_id'] for r in records]
    wanted = {r['patch_id']: float(r[metric]) for r in expected}
    if len(ids) != len(set(ids)) or set(ids) != set(wanted):
        raise ValueError('prediction IDs do not exactly match held-out samples')
    for r in records:
        if not np.isfinite([r[key], r['target']]).all():
            raise ValueError('nonfinite prediction or target')
        if not np.isclose(r['target'], wanted[r['patch_id']], rtol=1e-7, atol=1e-9):
            raise ValueError('prediction target does not match dataset')
    return [float(r[key]) for r in records], [float(r['target']) for r in records]

def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('dataset', help='path to dataset.json')
    ap.add_argument('workdir')
    ap.add_argument('--metric', default='Mz', choices=['Mz', 'Momega', 'Mp_sim'])
    ap.add_argument('--epochs', type=int, default=40)
    ap.add_argument('--seeds', type=int, nargs='+', default=[0])
    ap.add_argument('--device', default='cuda')
    ap.add_argument('--models', nargs='+', choices=list(MODELS), default=list(MODELS))
    ap.add_argument('--resnet-weights', type=Path, help='Local pretrained state dict; hash recorded')
    ap.add_argument('--ridge', action='store_true', help='also run the colour ridge')
    args = ap.parse_args()

    src = Path(args.dataset).resolve()
    src_dir = src.parent
    work = Path(args.workdir).resolve()
    data = json.loads(src.read_text())
    if args.epochs < 1 or len(set(args.seeds)) != len(args.seeds):
        raise ValueError('positive epochs and unique seeds required')
    if data.get('domain') not in {'real', 'synthetic'}:
        raise ValueError('research evaluation requires real or synthetic domain, never fixtures')
    from ml.aerial_features.pipeline import validate_splits
    validate_splits(data['samples'])
    if any(s['domain'] != data['domain'] for s in data['samples']):
        raise ValueError('sample domain disagrees with dataset')
    ids = [s['patch_id'] for s in data['samples']]
    if len(ids) != len(set(ids)):
        raise ValueError('duplicate patch IDs')
    missing = sum(args.metric not in s for s in data['samples'])
    if missing:   # e.g. Mp_sim on samples from captures without a control log: never zero-fill
        raise ValueError(f'{missing} samples have no {args.metric} label; build a dataset of samples that have it')
    if not np.isfinite([s[args.metric] for s in data['samples']]).all():
        raise ValueError('nonfinite labels')
    for sample in data['samples']:
        patch = (src_dir / sample['image']).resolve()
        if src_dir not in patch.parents or hashlib.sha256(patch.read_bytes()).hexdigest() != sample['patch_sha256']:
            raise ValueError('patch path or hash mismatch')
    if np.ptp([s[args.metric] for s in data['samples']]) == 0:
        raise ValueError('zero-variance labels cannot establish model skill')
    runs = sorted({s['run_id'] for s in data['samples']})
    if len(runs) < 3:
        raise SystemExit('need at least 3 runs for leave-one-run-out')
    work.mkdir(parents=True, exist_ok=False)
    protocol = vars(args).copy()
    protocol['resnet_weights'] = str(args.resnet_weights) if args.resnet_weights else None
    protocol['dataset_sha256'] = hashlib.sha256(src.read_bytes()).hexdigest()
    protocol['resnet_weights_sha256'] = (hashlib.sha256(args.resnet_weights.read_bytes()).hexdigest()
                                        if args.resnet_weights else None)
    protocol['evaluation_source_sha256'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    protocol['resnet_initialization'] = 'local pretrained weights' if args.resnet_weights else 'random; not paper-faithful'
    (work / 'protocol.json').write_text(json.dumps(protocol, indent=2))
    print(f'{len(data["samples"])} samples over {len(runs)} runs -> {len(runs)} folds')

    pooled = {m: {s: {'pred': [], 'act': []} for s in args.seeds} for m in args.models}
    if args.ridge:
        pooled['colour ridge'] = {args.seeds[0]: {'pred': [], 'act': []}}
    pooled['constant'] = {args.seeds[0]: {'pred': [], 'act': []}}
    per_fold = []

    for i, test_run in enumerate(runs):
        val_run = runs[(i + 1) % len(runs)]
        fold = work / f'fold_{i}_{test_run}'
        counts = write_fold(src_dir, fold, test_run, val_run)
        if any(counts[k] == 0 for k in ('train', 'val', 'test')):
            raise ValueError('empty fold partition')
        row = {'fold': i, 'test_run': test_run, 'counts': counts}
        ds = fold / 'dataset.json'
        expected = [s for s in data['samples'] if s['run_id'] == test_run]
        train = [s[args.metric] for s in data['samples'] if s['run_id'] not in {test_run, val_run}]
        constant = float(np.mean(train))
        pooled['constant'][args.seeds[0]]['pred'] += [constant] * len(expected)
        pooled['constant'][args.seeds[0]]['act'] += [s[args.metric] for s in expected]

        if args.ridge:
            out = fold / 'ridge.json'
            run_checked([sys.executable, 'scripts/colour_ridge_baseline.py',
                         str(ds), str(out), '--metric', args.metric], fold / 'ridge.log')
            rj = json.loads(out.read_text())
            if not len(rj['_pred']) == len(rj['_act']) == len(rj['_patch_ids']):
                raise ValueError('ridge prediction lengths disagree')
            rec = [dict(patch_id=i, target=a, ridge=p) for i, a, p in
                   zip(rj['_patch_ids'], rj['_act'], rj['_pred'])]
            p, a = validate_predictions(rec, expected, 'ridge', args.metric)
            row['colour ridge'] = spearman(p, a)
            pooled['colour ridge'][args.seeds[0]]['pred'] += p
            pooled['colour ridge'][args.seeds[0]]['act'] += a

        for name in args.models:
            mod = MODELS[name]
            rhos = []
            for seed in args.seeds:
                tr, ev = fold / f'{name}_s{seed}_tr', fold / f'{name}_s{seed}_ev'
                cmd = [sys.executable, '-m', mod, 'train', str(ds), str(tr),
                       '--metric', args.metric, '--epochs', str(args.epochs),
                       '--seed', str(seed), '--device', args.device]
                if name == 'resnet18' and args.resnet_weights:
                    cmd += ['--weights', str(args.resnet_weights.resolve())]
                run_checked(cmd, fold / f'{name}_s{seed}_train.log')
                run_checked([sys.executable, '-m', mod, 'evaluate', str(ds), str(ev),
                             '--metric', args.metric, '--checkpoint', str(tr / 'best.pt'),
                             '--device', args.device], fold / f'{name}_s{seed}_evaluate.log')
                rec = json.loads((ev / 'predictions.json').read_text())
                p, a = validate_predictions(rec, expected, name, args.metric)
                pooled[name][seed]['pred'] += p
                pooled[name][seed]['act'] += a
                rhos.append(spearman(p, a))
            row[name] = float(np.mean(rhos))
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
            if len(d['pred']) != len(data['samples']):
                raise ValueError('incomplete out-of-fold prediction coverage')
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
         'pooled': summary, 'seeds': args.seeds, 'epochs': args.epochs,
         'status': 'evaluation_complete_not_evidence_of_model_skill',
         'protocol': protocol}, indent=2, allow_nan=False))
    print(f'\nwrote {work}/loro_summary.json')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

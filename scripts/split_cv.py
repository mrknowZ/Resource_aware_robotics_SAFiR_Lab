#!/usr/bin/env python3
"""Cross-validation over EXPLICIT train/val/test run sets (strict spatial splits, transfer).

scripts/loro_cv.py holds out one run at a time (validation = next sorted run). Some
questions need other partitions: hold out a block of lanes with a buffer between it
and the training lanes (spatial leakage), or train on one track and test on another
(transfer, H6 of docs/plans/POSITIVE_CONTROL_PROGRAM_2026-09-26.md). This script runs
the SAME trainers, with the SAME checks, by importing loro_cv.py's helpers
(``MODELS``, ``run_checked``, ``validate_predictions``, ``spearman``) and calling the
model modules' ``train``/``evaluate`` CLIs exactly as loro_cv.py does.

  split_cv.py DATASET_JSON WORKDIR --folds FOLDS_JSON [--models ...] [--ridge] ...

FOLDS_JSON: ``[{"name": "west", "train": [runs], "val": [runs], "test": [runs]}, ...]``.
Runs absent from a fold (e.g. a buffer) are REMOVED from that fold's dataset copy, never
used. Every test run must appear in exactly one fold's test set (or none: then it is
simply not evaluated). The constant predictor is the training-split mean, as in loro_cv.

Writes ``WORKDIR/fold_<i>_<name>/`` (same file names as loro_cv.py, so
``scripts/bootstrap_eval.py WORKDIR --dataset DATASET_JSON`` can cluster by the true run),
``split_summary.json`` and ``protocol.json``. A fresh WORKDIR is required.
"""
import argparse
import hashlib
import importlib.util
import json
import shutil
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
_spec = importlib.util.spec_from_file_location('loro_cv', ROOT / 'scripts' / 'loro_cv.py')
loro = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(loro)


def write_fold(src_dir, dst_dir, fold, data):
    """Copy the dataset with splits from the fold spec; drop runs not in the fold."""
    dst_dir.mkdir(parents=True, exist_ok=False)
    role = {r: k for k in ('train', 'val', 'test') for r in fold[k]}
    keep = [dict(s, split=role[s['run_id']]) for s in data['samples'] if s['run_id'] in role]
    (dst_dir / 'patches').mkdir()
    for s in keep:
        shutil.copy2(src_dir / s['image'], dst_dir / s['image'])
    from ml.aerial_features.pipeline import validate_splits
    validate_splits(keep)
    d = {k: v for k, v in data.items() if k != 'samples'}
    d['samples'] = keep
    d['split_counts'] = {k: sum(s['split'] == k for s in keep) for k in ('train', 'val', 'test')}
    d['adaptations'] = d.get('adaptations', []) + [f'split_cv fold {fold["name"]}: {json.dumps({k: fold[k] for k in ("train", "val", "test")})}']
    (dst_dir / 'dataset.json').write_text(json.dumps(d, indent=2))
    return d['split_counts'], keep


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('dataset', help='path to dataset.json')
    ap.add_argument('workdir')
    ap.add_argument('--folds', type=Path, required=True)
    ap.add_argument('--metric', default='Mz', choices=['Mz', 'Momega', 'Mp_sim'])
    ap.add_argument('--epochs', type=int, default=40)
    ap.add_argument('--seeds', type=int, nargs='+', default=[0])
    ap.add_argument('--device', default='cuda')
    ap.add_argument('--models', nargs='+', choices=list(loro.MODELS), default=list(loro.MODELS))
    ap.add_argument('--resnet-weights', type=Path)
    ap.add_argument('--ridge', action='store_true')
    args = ap.parse_args()

    src = Path(args.dataset).resolve()
    src_dir = src.parent
    work = Path(args.workdir).resolve()
    data = json.loads(src.read_text())
    folds = json.loads(args.folds.read_text())
    if args.epochs < 1 or len(set(args.seeds)) != len(args.seeds):
        raise ValueError('positive epochs and unique seeds required')
    if data.get('domain') not in {'real', 'synthetic'}:
        raise ValueError('research evaluation requires real or synthetic domain, never fixtures')
    ids = [s['patch_id'] for s in data['samples']]
    if len(ids) != len(set(ids)):
        raise ValueError('duplicate patch IDs')
    missing = sum(args.metric not in s for s in data['samples'])
    if missing:   # e.g. Mp_sim on samples from captures without a control log: never zero-fill
        raise ValueError(f'{missing} samples have no {args.metric} label; build a dataset of samples that have it')
    for sample in data['samples']:
        patch = (src_dir / sample['image']).resolve()
        if src_dir not in patch.parents or hashlib.sha256(patch.read_bytes()).hexdigest() != sample['patch_sha256']:
            raise ValueError('patch path or hash mismatch')
    runs = {s['run_id'] for s in data['samples']}
    tested = []
    for f in folds:
        sets = [set(f[k]) for k in ('train', 'val', 'test')]
        if any(not s for s in sets):
            raise ValueError(f'fold {f["name"]}: empty train/val/test')
        if sets[0] & sets[1] or sets[0] & sets[2] or sets[1] & sets[2]:
            raise ValueError(f'fold {f["name"]}: a run is in two partitions')
        if not set().union(*sets) <= runs:
            raise ValueError(f'fold {f["name"]}: unknown runs {sorted(set().union(*sets) - runs)}')
        tested += f['test']
    if len(tested) != len(set(tested)):
        raise ValueError('a run is tested in more than one fold')
    work.mkdir(parents=True, exist_ok=False)
    protocol = vars(args).copy()
    protocol.update(dataset=str(src), workdir=str(work), folds=folds, folds_file=str(args.folds),
                    resnet_weights=str(args.resnet_weights) if args.resnet_weights else None,
                    dataset_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),
                    resnet_weights_sha256=(hashlib.sha256(args.resnet_weights.read_bytes()).hexdigest()
                                           if args.resnet_weights else None),
                    evaluation_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                    loro_cv_sha256=hashlib.sha256((ROOT / 'scripts' / 'loro_cv.py').read_bytes()).hexdigest())
    (work / 'protocol.json').write_text(json.dumps(protocol, indent=2))

    names = list(args.models) + (['colour ridge'] if args.ridge else []) + ['constant']
    pooled = {m: {s: {'pred': [], 'act': []} for s in (args.seeds if m in args.models else args.seeds[:1])}
              for m in names}
    per_fold = []
    for i, fold in enumerate(folds):
        fd = work / f'fold_{i}_{fold["name"]}'
        counts, keep = write_fold(src_dir, fd, fold, data)
        ds = fd / 'dataset.json'
        expected = [s for s in keep if s['split'] == 'test']
        constant = float(np.mean([s[args.metric] for s in keep if s['split'] == 'train']))
        row = {'fold': i, 'name': fold['name'], 'counts': counts, 'constant': constant}
        pooled['constant'][args.seeds[0]]['pred'] += [constant] * len(expected)
        pooled['constant'][args.seeds[0]]['act'] += [s[args.metric] for s in expected]
        if args.ridge:
            out = fd / 'ridge.json'
            loro.run_checked([sys.executable, 'scripts/colour_ridge_baseline.py', str(ds), str(out),
                              '--metric', args.metric], fd / 'ridge.log')
            rj = json.loads(out.read_text())
            rec = [dict(patch_id=p, target=a, ridge=q) for p, a, q in
                   zip(rj['_patch_ids'], rj['_act'], rj['_pred'])]
            p, a = loro.validate_predictions(rec, expected, 'ridge', args.metric)
            row['colour ridge'] = loro.spearman(p, a)
            pooled['colour ridge'][args.seeds[0]]['pred'] += p
            pooled['colour ridge'][args.seeds[0]]['act'] += a
        for name in args.models:
            mod = loro.MODELS[name]
            rhos = []
            for seed in args.seeds:
                tr, ev = fd / f'{name}_s{seed}_tr', fd / f'{name}_s{seed}_ev'
                cmd = [sys.executable, '-m', mod, 'train', str(ds), str(tr), '--metric', args.metric,
                       '--epochs', str(args.epochs), '--seed', str(seed), '--device', args.device]
                if name == 'resnet18' and args.resnet_weights:
                    cmd += ['--weights', str(args.resnet_weights.resolve())]
                loro.run_checked(cmd, fd / f'{name}_s{seed}_train.log')
                loro.run_checked([sys.executable, '-m', mod, 'evaluate', str(ds), str(ev),
                                  '--metric', args.metric, '--checkpoint', str(tr / 'best.pt'),
                                  '--device', args.device], fd / f'{name}_s{seed}_evaluate.log')
                rec = json.loads((ev / 'predictions.json').read_text())
                p, a = loro.validate_predictions(rec, expected, name, args.metric)
                pooled[name][seed]['pred'] += p
                pooled[name][seed]['act'] += a
                rhos.append(loro.spearman(p, a))
            row[name] = float(np.mean(rhos))
        per_fold.append(row)
        print(f'  fold {i} ({fold["name"]}, {counts}): constant value {constant:.3f}; rho ' + '  '.join(
            f'{k}={row[k]:+.3f}' for k in row if k in names and k != 'constant'))

    n_tested = sum(1 for s in data['samples'] if s['run_id'] in set(tested))
    summary = {}
    for name, seeds in pooled.items():
        rs, rmses, maes = [], [], []
        for seed, d in seeds.items():
            if len(d['pred']) != n_tested:
                raise ValueError('incomplete prediction coverage of the tested runs')
            p, a = np.array(d['pred']), np.array(d['act'])
            rs.append(loro.spearman(p, a))
            rmses.append(float(np.sqrt(np.mean((p - a) ** 2))))
            maes.append(float(np.mean(np.abs(p - a))))
        summary[name] = {'spearman': float(np.mean(rs)), 'rmse': float(np.mean(rmses)),
                         'mae': float(np.mean(maes)), 'n': n_tested}
        print(f'{name:<16} rho {np.mean(rs):+.3f}  RMSE {np.mean(rmses):.4f}  MAE {np.mean(maes):.4f}  n {n_tested}')
    (work / 'split_summary.json').write_text(json.dumps(
        {'dataset': str(src), 'per_fold': per_fold, 'pooled': summary, 'seeds': args.seeds,
         'epochs': args.epochs, 'status': 'evaluation_complete_not_evidence_of_model_skill',
         'protocol': protocol}, indent=2, allow_nan=False))
    print(f'wrote {work}/split_summary.json')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

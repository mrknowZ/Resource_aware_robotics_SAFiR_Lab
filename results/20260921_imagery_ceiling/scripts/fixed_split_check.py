#!/usr/bin/env python3
"""Secondary check: same feature families, but scored on the dataset's ORIGINAL
fixed train/val/test split (the protocol that produced the +0.417 reference
figure), not the LORO rotating holdout used everywhere else in this
investigation. Included only to see whether the fixed split itself is beaten
by anything, and to compare its single-split rho against the LORO fold spread.
Not the primary answer -- see RESULTS.md for why LORO is the trustworthy number.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from lib import spearman, ridge_fit, load_dataset, ALPHA_GRID
from features import FAMILIES

DATASET = '/home/holetown/resource_aware_exploration/results/20260921_dataset_rebuild_corrected/dataset/dataset.json'
OUT = Path('/home/holetown/resource_aware_exploration/results/20260921_imagery_ceiling/data/fixed_split_check.json')


def fit_eval(Xtr, ytr, Xva, yva, Xte, yte):
    mu, sd = Xtr.mean(0), Xtr.std(0)
    sd[sd == 0] = 1.0
    Ztr, Zva, Zte = (Xtr - mu) / sd, (Xva - mu) / sd, (Xte - mu) / sd
    best_a, best_rmse = ALPHA_GRID[0], np.inf
    for a in ALPHA_GRID:
        w, b = ridge_fit(Ztr, ytr, a)
        rmse = float(np.sqrt(np.mean((Zva @ w + b - yva) ** 2)))
        if rmse < best_rmse:
            best_rmse, best_a = rmse, a
    w, b = ridge_fit(Ztr, ytr, best_a)
    pred = Zte @ w + b
    return spearman(pred, yte), best_a


def main():
    data, base = load_dataset(DATASET)
    samples = data['samples']
    split = {}
    for s in samples:
        split.setdefault(s['split'], []).append(s)
    y = {k: np.array([s['Mz'] for s in v], dtype=float) for k, v in split.items()}
    paths = {k: [base / s['image'] for s in v] for k, v in split.items()}

    feats_by_split = {}
    for name, (names, fn) in FAMILIES.items():
        feats_by_split[name] = {k: np.array([fn(p) for p in paths[k]]) for k in split}

    results = {}
    for name in FAMILIES:
        rho, alpha = fit_eval(feats_by_split[name]['train'], y['train'],
                               feats_by_split[name]['val'], y['val'],
                               feats_by_split[name]['test'], y['test'])
        results[name] = {'spearman': rho, 'alpha': alpha, 'n_test': len(y['test'])}
        print(f'{name:<12} spearman={rho:+.3f}  alpha={alpha:g}')

    for name in FAMILIES:
        if name == 'colour7':
            continue
        Xtr = np.concatenate([feats_by_split['colour7']['train'], feats_by_split[name]['train']], axis=1)
        Xva = np.concatenate([feats_by_split['colour7']['val'], feats_by_split[name]['val']], axis=1)
        Xte = np.concatenate([feats_by_split['colour7']['test'], feats_by_split[name]['test']], axis=1)
        rho, alpha = fit_eval(Xtr, y['train'], Xva, y['val'], Xte, y['test'])
        tag = f'colour7+{name}'
        results[tag] = {'spearman': rho, 'alpha': alpha, 'n_test': len(y['test'])}
        print(f'{tag:<12} spearman={rho:+.3f}  alpha={alpha:g}')

    Xtr = np.concatenate([feats_by_split[n]['train'] for n in FAMILIES], axis=1)
    Xva = np.concatenate([feats_by_split[n]['val'] for n in FAMILIES], axis=1)
    Xte = np.concatenate([feats_by_split[n]['test'] for n in FAMILIES], axis=1)
    rho, alpha = fit_eval(Xtr, y['train'], Xva, y['val'], Xte, y['test'])
    results['all_families_combined'] = {'spearman': rho, 'alpha': alpha, 'n_test': len(y['test'])}
    print(f'{"all_combined":<12} spearman={rho:+.3f}  alpha={alpha:g}')

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({'dataset': DATASET, 'split_counts': data['split_counts'],
                                'results': results}, indent=2))
    print(f'\nwrote {OUT}')


if __name__ == '__main__':
    main()

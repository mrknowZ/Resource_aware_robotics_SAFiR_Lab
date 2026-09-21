#!/usr/bin/env python3
"""Part 2: colour space and texture feature families, each scored separately.

Families (all computed on the native 64x64 patch):
  colour7   the established 7-feature baseline (RGB means + derived stats)
  hsv       hue (circular mean/std... actually cos/sin of mean angle), sat, val stats
  lab       CIE L*a*b* channel means/stds (via PIL's built-in RGB->LAB)
  gradient  Sobel-ish gradient magnitude mean/std (edge energy)
  lbp       uniform local binary pattern histogram (10 bins), P=8 R=1
  fft       radial power-spectrum energy fraction in 4 frequency bands (DC excluded)

Each family is scored alone under the same run-level rotating LORO ridge
protocol as Part 1. Combinations (colour7+family, and everything together)
are scored too, to see whether any family adds signal ON TOP of colour7 --
not just whether it correlates alone.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from lib import loro_cv, load_dataset
from features import FAMILIES

DATASET = '/home/holetown/resource_aware_exploration/results/20260921_dataset_rebuild_corrected/dataset/dataset.json'
OUT = Path('/home/holetown/resource_aware_exploration/results/20260921_imagery_ceiling/data/part2_colorspace_texture.json')


def main():
    data, base = load_dataset(DATASET)
    samples = data['samples']
    run_ids = [s['run_id'] for s in samples]
    y = np.array([s['Mz'] for s in samples], dtype=float)
    patch_ids = [s['patch_id'] for s in samples]
    paths = [base / s['image'] for s in samples]

    feats = {}
    for name, (names, fn) in FAMILIES.items():
        feats[name] = np.array([fn(p) for p in paths])
        assert np.isfinite(feats[name]).all(), f'{name} produced non-finite values'
        print(f'{name}: {feats[name].shape[1]} features -> {names}')

    results = {}

    def run(tag, X):
        res = loro_cv(X, y, run_ids, patch_ids=patch_ids)
        res.pop('_pooled_pred', None)
        results[tag] = res
        print(f'{tag:<28} pooled rho={res["pooled_spearman"]:+.3f}  '
              f'fold mean={res["fold_spearman_mean"]:+.3f} std={res["fold_spearman_std"]:.3f} '
              f'[{res["fold_spearman_min"]:+.3f}, {res["fold_spearman_max"]:+.3f}]  n={res["n"]}')

    # each family alone
    for name in FAMILIES:
        run(name, feats[name])

    # colour7 + each other family
    for name in FAMILIES:
        if name == 'colour7':
            continue
        X = np.concatenate([feats['colour7'], feats[name]], axis=1)
        run(f'colour7+{name}', X)

    # kitchen sink: everything together
    X_all = np.concatenate([feats[n] for n in FAMILIES], axis=1)
    run('all_families_combined', X_all)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({
        'dataset': DATASET,
        'family_feature_names': {k: v[0] for k, v in FAMILIES.items()},
        'n_samples': len(samples), 'n_runs': len(set(run_ids)),
        'results': results,
    }, indent=2))
    print(f'\nwrote {OUT}')


if __name__ == '__main__':
    main()

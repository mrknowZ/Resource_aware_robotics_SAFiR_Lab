#!/usr/bin/env python3
"""Part 1: resolution ablation.

Degrades the existing 64x64 patches to 32/16/8/4/2/1 via box-filter
downsampling, recomputes the SAME 7 colour features at each resolution, and
runs the SAME run-level rotating holdout (9 folds) ridge protocol. Because
mean_r/g/b/greenness/brightness/colour_spread are whole-image means, a
box-filter downsample leaves them ~unchanged; only overall_std (spatial
variation within the patch) changes with resolution, collapsing to exactly 0
at 1x1. This isolates how much the ridge model actually leans on spatial
structure vs a single average colour.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from lib import loro_cv, load_dataset
from features import colour7_at_resolution, COLOUR7_NAMES

DATASET = '/home/holetown/resource_aware_exploration/results/20260921_dataset_rebuild_corrected/dataset/dataset.json'
OUT = Path('/home/holetown/resource_aware_exploration/results/20260921_imagery_ceiling/data/part1_resolution.json')
RESOLUTIONS = [64, 32, 16, 8, 4, 2, 1]


def main():
    data, base = load_dataset(DATASET)
    samples = data['samples']
    run_ids = [s['run_id'] for s in samples]
    y = np.array([s['Mz'] for s in samples], dtype=float)
    patch_ids = [s['patch_id'] for s in samples]
    paths = [base / s['image'] for s in samples]

    results = {}
    for size in RESOLUTIONS:
        X = np.array([colour7_at_resolution(p, size) for p in paths])
        # sanity: overall_std should shrink monotonically with size; check finiteness
        assert np.isfinite(X).all()
        res = loro_cv(X, y, run_ids, patch_ids=patch_ids)
        res.pop('_pooled_pred', None)
        results[size] = res
        print(f'{size:>3}x{size:<3}  pooled rho={res["pooled_spearman"]:+.3f}  '
              f'fold mean={res["fold_spearman_mean"]:+.3f} std={res["fold_spearman_std"]:.3f} '
              f'[{res["fold_spearman_min"]:+.3f}, {res["fold_spearman_max"]:+.3f}]  n={res["n"]}')

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({
        'dataset': DATASET, 'resolutions': RESOLUTIONS, 'features': COLOUR7_NAMES,
        'n_samples': len(samples), 'n_runs': len(set(run_ids)),
        'results': {str(k): v for k, v in results.items()},
    }, indent=2))
    print(f'\nwrote {OUT}')


if __name__ == '__main__':
    main()

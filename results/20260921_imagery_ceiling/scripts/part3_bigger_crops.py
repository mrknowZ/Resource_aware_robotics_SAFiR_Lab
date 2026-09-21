#!/usr/bin/env python3
"""Part 3: re-extract patches at larger ground extent directly from source frames.

Uses ml.aerial_features.pipeline.aligned_patch (read-only import; this is the
exact function that produced the shipped 64x64/2m patches -- verified byte-
identical against the dataset's existing patches for the same
(image, homography, pose, 2m, 64px) inputs before this script was written) to
re-crop each sample's SOURCE nadir frame at a wider ground extent (8m, 16m) and
higher pixel count (128x128), centred on the exact same robot pose.

The nadir footprint is altitude-dependent and varies across this dataset's
runs (measured 11.49-25.59 m across the 1280x1280 frame, not a fixed 11.55 m),
so survival is determined per-sample by whether aligned_patch's own bounds
check succeeds -- not by a blanket assumption. Every attempted extraction is
counted; failures are recorded with the reason so nothing is silently dropped.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from lib import loro_cv, load_dataset
from features import colour7_from_array, COLOUR7_NAMES, FAMILIES

REPO = Path('/home/holetown/resource_aware_exploration')
sys.path.insert(0, str(REPO))
from ml.aerial_features.pipeline import aligned_patch  # noqa: E402  (read-only use)

SCRATCHPAD = Path('/tmp/claude-1000/-home-holetown-resource-aware-exploration/'
                   'f2063714-ea86-445b-ade7-4432876d20a3/scratchpad')
DATASET = REPO / 'results/20260921_dataset_rebuild_corrected/dataset/dataset.json'
OUT_DIR = REPO / 'results/20260921_imagery_ceiling/data'
CROP_SCRATCH = Path('/tmp/imagery_ceiling_scratch/crops')

PIXELS = 128
# (extent_m, pixels): 2m/64px reproduces the shipped patch as a pipeline sanity
# check; 2m/128px isolates "more pixels, same footprint" from "more footprint";
# 4/6m fill in between the requested 8/16m so the extent curve has more than
# one (severely underpowered) point before the requested extents are hit.
EXTENT_PIXEL_PAIRS = [(2.0, 64), (2.0, 128), (4.0, 128), (6.0, 128), (8.0, 128), (16.0, 128)]


def main():
    data, base = load_dataset(DATASET)
    samples = data['samples']

    # load one manifest per run, index images by timestamp for nearest-match lookup
    manifests = {}
    for s in samples:
        rid = s['run_id']
        if rid not in manifests:
            m = json.loads((SCRATCHPAD / f'imp_{rid}' / 'run_manifest.json').read_text())
            imgs = m['images']
            manifests[rid] = {
                't': np.array([im['t'] for im in imgs]),
                'images': imgs,
            }

    all_results = {}
    for extent, pixels in EXTENT_PIXEL_PAIRS:
        n_ok, n_fail = 0, 0
        fail_reasons = {}
        kept_idx, feats, feats_all_families = [], [], []
        crop_dir = CROP_SCRATCH / f'{extent:g}m_{pixels}px'
        crop_dir.mkdir(parents=True, exist_ok=True)
        for i, s in enumerate(samples):
            rid = s['run_id']
            man = manifests[rid]
            j = int(np.argmin(np.abs(man['t'] - s['image_time_mapped'])))
            t_diff = abs(man['t'][j] - s['image_time_mapped'])
            img_entry = man['images'][j]
            try:
                if t_diff > 1e-6:
                    raise ValueError(f'no timestamp match (nearest diff {t_diff:.4f}s)')
                src_img = Image.open(img_entry['path'])
                patch = aligned_patch(src_img, img_entry['world_to_pixel'], s['xy_yaw'],
                                       extent, pixels)
            except ValueError as e:
                n_fail += 1
                fail_reasons[str(e)] = fail_reasons.get(str(e), 0) + 1
                continue
            n_ok += 1
            kept_idx.append(i)
            a = np.asarray(patch, dtype=np.float64) / 255.0
            feats.append(colour7_from_array(a))
            fam_vec = []
            for name, (names, fn) in FAMILIES.items():
                if name == 'colour7':
                    continue
                png_path = crop_dir / f'{s["patch_id"]}.png'
                if not png_path.exists():
                    patch.save(png_path)
                fam_vec.append(fn(png_path))
            feats_all_families.append(np.concatenate(fam_vec))
            if n_ok <= 3:
                patch.save(crop_dir / f'{s["patch_id"]}.png')

        y_all = np.array([s['Mz'] for s in samples], dtype=float)
        run_ids_all = [s['run_id'] for s in samples]
        patch_ids_all = [s['patch_id'] for s in samples]
        kept_idx = np.array(kept_idx, dtype=int)
        y = y_all[kept_idx]
        run_ids = [run_ids_all[k] for k in kept_idx]
        patch_ids = [patch_ids_all[k] for k in kept_idx]
        X7 = np.array(feats)
        Xall = np.concatenate([X7, np.array(feats_all_families)], axis=1) if len(feats) else X7

        n_runs_survived = len(set(run_ids))
        tag = f'{extent:g}m_{pixels}px'
        print(f'\n=== extent={extent:g} m  pixels={pixels}  ===')
        print(f'survived: {n_ok}/{len(samples)}  runs represented: {n_runs_survived}/9')
        print('fail reasons:', fail_reasons)

        entry = {
            'extent_m': extent, 'pixels': pixels,
            'n_survived': n_ok, 'n_total': len(samples), 'n_failed': n_fail,
            'fail_reasons': fail_reasons,
            'runs_survived': sorted(set(run_ids)),
            'per_run_survival': {
                rid: {'survived': sum(1 for r in run_ids if r == rid),
                      'total': sum(1 for s in samples if s['run_id'] == rid)}
                for rid in sorted(set(run_ids_all))
            },
        }

        if n_ok > 0 and n_runs_survived >= 3:
            res7 = loro_cv(X7, y, run_ids, patch_ids=patch_ids)
            res7.pop('_pooled_pred', None)
            entry['colour7'] = res7
            print(f'colour7   pooled rho={res7["pooled_spearman"]:+.3f}  '
                  f'fold std={res7["fold_spearman_std"]:.3f} '
                  f'[{res7["fold_spearman_min"]:+.3f},{res7["fold_spearman_max"]:+.3f}]  n={res7["n"]}')

            resall = loro_cv(Xall, y, run_ids, patch_ids=patch_ids)
            resall.pop('_pooled_pred', None)
            entry['all_families'] = resall
            print(f'all_fams  pooled rho={resall["pooled_spearman"]:+.3f}  '
                  f'fold std={resall["fold_spearman_std"]:.3f} '
                  f'[{resall["fold_spearman_min"]:+.3f},{resall["fold_spearman_max"]:+.3f}]  n={resall["n"]}')
        else:
            entry['note'] = 'too few surviving runs for leave-one-run-out CV'
            print('SKIPPED ridge: too few surviving runs for LORO CV')

        all_results[tag] = entry

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / 'part3_bigger_crops.json'
    out_path.write_text(json.dumps({
        'dataset': str(DATASET), 'extent_pixel_pairs': EXTENT_PIXEL_PAIRS,
        'results': all_results,
    }, indent=2))
    print(f'\nwrote {out_path}')
    print(f'sample crop PNGs kept in {CROP_SCRATCH} (scratch, not part of deliverable)')


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Ground overlap of test patches with training patches, per split (workstream E, 2026-09-26).

  pc_patch_overlap.py DATASET_NAME OUT_JSON (--loro | --folds FOLDS_JSON) [--label NAME]

For every test sample: the largest fraction of its 5 m ground square (centre ``xy_yaw``,
rotated by its yaw) that is covered by any ONE training-run patch of the same fold
(training runs as in scripts/loro_cv.py / scripts/split_cv.py; validation runs excluded).
Computed on a 21 x 21 point grid inside the test square (exact up to the grid). Geometry
only -- on the permuted held-out track the same ground carries a different surface.
Label-blind; nothing is modified. Appends/overwrites the entry ``--label`` in OUT_JSON.
"""

if __package__:
    from .field.output_safety import guard_outputs, add_overwrite_argument
else:
    try:
        from field.output_safety import guard_outputs, add_overwrite_argument
    except ModuleNotFoundError:  # file-based test imports from the repository root
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument
import argparse
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def grid_points(x, y, yaw, size, n=21):
    u = (np.arange(n) + 0.5) / n * size - size / 2
    a, b = np.meshgrid(u, u)
    a, b = a.ravel(), b.ravel()
    return np.c_[x + a * np.cos(yaw) - b * np.sin(yaw), y + a * np.sin(yaw) + b * np.cos(yaw)]


def inside(pts, x, y, yaw, size):
    dx, dy = pts[:, 0] - x, pts[:, 1] - y
    al = dx * np.cos(yaw) + dy * np.sin(yaw)
    la = -dx * np.sin(yaw) + dy * np.cos(yaw)
    return (np.abs(al) <= size / 2) & (np.abs(la) <= size / 2)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('dataset_name')
    ap.add_argument('out', type=Path)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--loro', action='store_true')
    g.add_argument('--folds', type=Path)
    ap.add_argument('--label', required=True)
    add_overwrite_argument(ap)
    a = ap.parse_args()
    guard_outputs([a.out], overwrite=a.overwrite)
    S = json.loads((ROOT / 'datasets' / a.dataset_name / 'dataset' / 'dataset.json').read_text())['samples']
    runs = sorted({s['run_id'] for s in S})
    if a.loro:
        folds = [{'name': r, 'test': [r], 'val': [runs[(i + 1) % len(runs)]],
                  'train': [u for u in runs if u not in (r, runs[(i + 1) % len(runs)])]}
                 for i, r in enumerate(runs)]
    else:
        folds = json.loads(a.folds.read_text())
    best = []
    for f in folds:
        train = [s for s in S if s['run_id'] in f['train']]
        for s in (s for s in S if s['run_id'] in f['test']):
            pts = grid_points(*s['xy_yaw'], s['patch_size_m'])
            cov = max(inside(pts, *t['xy_yaw'], t['patch_size_m']).mean() for t in train)
            best.append(float(cov))
    b = np.array(best)
    res = {'dataset': a.dataset_name, 'folds': a.folds.name if a.folds else 'loro', 'n_test': len(b),
           'max_overlap_median': float(np.median(b)), 'max_overlap_p10': float(np.percentile(b, 10)),
           'max_overlap_p90': float(np.percentile(b, 90)), 'frac_ge_0p8': float(np.mean(b >= 0.8)),
           'frac_le_0p5': float(np.mean(b <= 0.5))}
    out = json.loads(a.out.read_text()) if a.out.exists() else {}
    out[a.label] = res
    a.out.write_text(json.dumps(out, indent=2))
    print(a.label, json.dumps(res))


if __name__ == '__main__':
    raise SystemExit(main())

#!/usr/bin/env python3
"""Strict folds for paper_protocol_cv.py --folds-json from a dataset's spatial blocks (site_id). Labels are NOT read:
blocks are taken in name order, largest first, and each goes to the fold with the fewest samples so far.

Usage: make_block_folds.py DATASET_JSON OUT_JSON [--k 5]
"""

if __package__:
    from .output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
else:
    try:
        from output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
    except ModuleNotFoundError:  # importlib file-based loading from repository tests
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
import argparse
import json
from collections import Counter
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from ml.data_readiness.boundaries import validate_samples


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('dataset'); ap.add_argument('out'); ap.add_argument('--k', type=int, default=5)
    add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs([a.out], overwrite=a.overwrite)
    samples = json.load(open(a.dataset))['samples']
    validate_samples(samples)
    n = Counter(s['site_id'] for s in samples)
    if a.k < 2 or a.k > len(n):
        raise ValueError('fold count must leave nonempty test groups and a training pool')
    folds = [[] for _ in range(a.k)]; size = [0] * a.k
    for b in sorted(n, key=lambda b: (-n[b], b)):
        i = min(range(a.k), key=lambda i: (size[i], i)); folds[i].append(b); size[i] += n[b]
    out = [dict(name=f'blocks{i}', field='site_id', test=sorted(f)) for i, f in enumerate(folds)]
    json.dump(out, open(a.out, 'w'), indent=1)
    print(json.dumps(dict(sizes=size, folds=out)))


if __name__ == '__main__':
    main()

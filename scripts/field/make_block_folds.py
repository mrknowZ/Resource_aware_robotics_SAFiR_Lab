#!/usr/bin/env python3
"""Strict folds for paper_protocol_cv.py --folds-json from a dataset's spatial blocks (site_id). Labels are NOT read:
blocks are taken in name order, largest first, and each goes to the fold with the fewest samples so far.

Usage: make_block_folds.py DATASET_JSON OUT_JSON [--k 5]
"""
import argparse
import json
from collections import Counter


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('dataset'); ap.add_argument('out'); ap.add_argument('--k', type=int, default=5)
    a = ap.parse_args()
    n = Counter(s['site_id'] for s in json.load(open(a.dataset))['samples'])
    folds = [[] for _ in range(a.k)]; size = [0] * a.k
    for b in sorted(n, key=lambda b: (-n[b], b)):
        i = min(range(a.k), key=lambda i: (size[i], i)); folds[i].append(b); size[i] += n[b]
    out = [dict(name=f'blocks{i}', field='site_id', test=sorted(f)) for i, f in enumerate(folds)]
    json.dump(out, open(a.out, 'w'), indent=1)
    print(json.dumps(dict(sizes=size, folds=out)))


if __name__ == '__main__':
    main()

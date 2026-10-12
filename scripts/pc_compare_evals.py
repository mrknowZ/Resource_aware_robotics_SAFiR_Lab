#!/usr/bin/env python3
"""Paired comparison of two evaluations of the SAME test samples (workstream E, 2026-09-26).

  pc_compare_evals.py EVAL_A EVAL_B --dataset DATASET_JSON --out OUT_JSON [--n-boot 5000]

EVAL_A / EVAL_B are scripts/loro_cv.py or scripts/split_cv.py work directories whose test
sets cover the same patch_ids (e.g. H6: transfer from the seed-0 track vs leave-one-run-out
within the held-out track). Seed-mean predictions are read with bootstrap_eval.collect;
clusters = the sample's run in DATASET_JSON. For every model present in both: RMSE(A),
RMSE(B), RMSE(A) - RMSE(B) with a paired cluster-bootstrap 95 % CI. Also each side's
constant RMSE. Nothing is retrained.
"""

if __package__:
    from .field.output_safety import guard_outputs, add_overwrite_argument
else:
    try:
        from field.output_safety import guard_outputs, add_overwrite_argument
    except ModuleNotFoundError:  # file-based test imports from the repository root
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument
import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location('bootstrap_eval', ROOT / 'scripts' / 'bootstrap_eval.py')
be = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(be)


def rmse(p, t):
    return float(np.sqrt(np.mean((np.asarray(p) - np.asarray(t)) ** 2)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('eval_a', type=Path)
    ap.add_argument('eval_b', type=Path)
    ap.add_argument('--dataset', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--n-boot', type=int, default=5000)
    add_overwrite_argument(ap)
    a = ap.parse_args()
    guard_outputs([a.out], overwrite=a.overwrite)
    run_of = {s['patch_id']: s['run_id'] for s in json.loads(a.dataset.read_text())['samples']}
    A, B = be.collect(a.eval_a, run_of), be.collect(a.eval_b, run_of)
    if set(A) != set(B):
        raise SystemExit(f'test sets differ: {len(set(A) ^ set(B))} ids not shared')
    for pid in A:
        if abs(A[pid]['target'] - B[pid]['target']) > 1e-9:
            raise SystemExit(f'target mismatch {pid}')
    models = [m for m in ('resnet18', 'dinov2', 'dinov3', 'colour ridge', 'constant')
              if all(m in A[p] and m in B[p] for p in A)]
    ids = sorted(A)
    runs = sorted({A[p]['run'] for p in ids})
    by = {u: [p for p in ids if A[p]['run'] == u] for u in runs}
    rng = np.random.default_rng(0)
    boot = {m: [] for m in models}
    for _ in range(a.n_boot):
        s = [p for u in rng.choice(runs, size=len(runs), replace=True) for p in by[u]]
        t = [A[p]['target'] for p in s]
        for m in models:
            boot[m].append(rmse([A[p][m] for p in s], t) - rmse([B[p][m] for p in s], t))
    t = [A[p]['target'] for p in ids]
    res = {'eval_a': str(a.eval_a), 'eval_b': str(a.eval_b), 'n': len(ids), 'n_runs': len(runs),
           'n_boot': a.n_boot, 'models': {}}
    for m in models:
        ra, rb = rmse([A[p][m] for p in ids], t), rmse([B[p][m] for p in ids], t)
        res['models'][m] = {'rmse_a': ra, 'rmse_b': rb, 'd_rmse': ra - rb,
                            'd_rmse_ci': [float(np.percentile(boot[m], 2.5)), float(np.percentile(boot[m], 97.5))]}
        print(f"{m:<14} A {ra:.4f}  B {rb:.4f}  A-B {ra - rb:+.4f} "
              f"[{res['models'][m]['d_rmse_ci'][0]:+.4f}, {res['models'][m]['d_rmse_ci'][1]:+.4f}]")
    a.out.write_text(json.dumps(res, indent=2))
    print(f'wrote {a.out}')


if __name__ == '__main__':
    raise SystemExit(main())

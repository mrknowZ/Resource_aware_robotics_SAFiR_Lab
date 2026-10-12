#!/usr/bin/env python3
"""Paired comparison of two evaluations of the SAME view/metric built from different datasets (W6, 2026-10-02),
e.g. the standard drone view vs the tilt-registered drone view, restricted to the samples both hold.

  compare_evals_common.py --a EVAL_A --b EVAL_B --out DIR [--label-a std --label-b tiltreg] [--surfaces S.json]

Only patch_ids present in both evaluations AND with the same target (|Δ| <= --target-tol) are compared, so label
differences from re-smoothing over a different sample set cannot masquerade as a model difference (counts reported).
Per model (seeds averaged per sample, scripts/bootstrap_eval.collect): RMSE_a, RMSE_b, RMSE_b − RMSE_a with a 95 %
cluster bootstrap by run (whole runs resampled, same resample for both, i.e. paired), plus each one minus its own
training-mean constant. Output: <out>/common_comparison.json, COMMON_COMPARISON.md.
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
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bootstrap_eval import MODELS, collect  # noqa: E402


def rmse(p, a):
    return float(np.sqrt(np.mean((np.asarray(p) - np.asarray(a)) ** 2)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--a', type=Path, required=True)
    ap.add_argument('--b', type=Path, required=True)
    ap.add_argument('--label-a', default='a')
    ap.add_argument('--label-b', default='b')
    ap.add_argument('--surfaces', type=Path, nargs='*', default=[])
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--target-tol', type=float, default=1e-9)
    ap.add_argument('--n-boot', type=int, default=5000)
    ap.add_argument('--seed', type=int, default=0)
    add_overwrite_argument(ap)
    a = ap.parse_args()
    guard_outputs([a.out], overwrite=a.overwrite)
    run_of = {}
    for d in (a.a, a.b):
        run_of.update({s['patch_id']: s['run_id'] for s in json.loads((d / 'cluster_map.json').read_text())['samples']})
    A, B = collect(a.a, run_of), collect(a.b, run_of)
    common = sorted(set(A) & set(B))
    same = [p for p in common if abs(A[p]['target'] - B[p]['target']) <= a.target_tol]
    pids = same
    if len(pids) < 10:
        sys.exit(f'only {len(pids)} common samples with equal targets')
    surf = {}
    for f in a.surfaces:
        surf.update({k: v['surface'] for k, v in json.loads(f.read_text())['labels'].items()})
    t = np.array([A[p]['target'] for p in pids])
    ca = np.array([A[p]['constant'] for p in pids]); cb = np.array([B[p]['constant'] for p in pids])
    runs = sorted({A[p]['run'] for p in pids})
    idx = {u: np.array([i for i, p in enumerate(pids) if A[p]['run'] == u]) for u in runs}
    rng = np.random.default_rng(a.seed)
    boots = [np.concatenate([idx[u] for u in rng.choice(runs, len(runs))]) for _ in range(a.n_boot)]
    groups = {'whole': np.ones(len(pids), bool)}
    if surf and all(p in surf for p in pids):
        for s in sorted({surf[p] for p in pids}):
            groups[f'surface: {s}'] = np.array([surf[p] == s for p in pids])
    models = [m for m in MODELS if all(m in A[p] and m in B[p] for p in pids)]
    out = {'a': str(a.a), 'b': str(a.b), 'n_a': len(A), 'n_b': len(B), 'n_common': len(common),
           'n_common_same_target': len(pids), 'n_runs': len(runs), 'models': {}}
    lines = [f'# {a.label_b} vs {a.label_a} on common samples', '',
             f'{a.label_a}: `{a.a}` ({len(A)} samples); {a.label_b}: `{a.b}` ({len(B)}). Common {len(common)}, '
             f'with identical targets {len(pids)} (compared), {len(runs)} runs, {a.n_boot} paired cluster-by-run '
             f'resamples. Δ = RMSE_{a.label_b} − RMSE_{a.label_a} (< 0: {a.label_b} better).', '',
             f'| model | row | n | RMSE {a.label_a} (−const [CI]) | RMSE {a.label_b} (−const [CI]) | Δ [CI] | verdict |',
             '|---|---|---|---|---|---|---|']
    f = lambda x, c: f'{x:+.3f} [{c[0]:+.3f}, {c[1]:+.3f}]'  # noqa: E731
    for m in models:
        pa = np.array([A[p][m] for p in pids]); pb = np.array([B[p][m] for p in pids])
        out['models'][m] = {}
        for g, mask in groups.items():
            bs = {'d': [], 'ac': [], 'bc': []}
            for bb in boots:
                bb = bb[mask[bb]]
                if len(bb) < 2:
                    continue
                ra, rb = rmse(pa[bb], t[bb]), rmse(pb[bb], t[bb])
                bs['d'].append(rb - ra); bs['ac'].append(ra - rmse(ca[bb], t[bb])); bs['bc'].append(rb - rmse(cb[bb], t[bb]))
            ci = {k: np.percentile(v, [2.5, 97.5]).tolist() for k, v in bs.items()}
            ra, rb = rmse(pa[mask], t[mask]), rmse(pb[mask], t[mask])
            r = {'n': int(mask.sum()), 'rmse_a': ra, 'rmse_b': rb, 'b_minus_a': rb - ra, 'b_minus_a_ci': ci['d'],
                 'a_minus_const': ra - rmse(ca[mask], t[mask]), 'a_minus_const_ci': ci['ac'],
                 'b_minus_const': rb - rmse(cb[mask], t[mask]), 'b_minus_const_ci': ci['bc']}
            r['verdict'] = (f'{a.label_b} better' if ci['d'][1] < 0 else f'{a.label_a} better' if ci['d'][0] > 0
                            else 'no reliable difference')
            out['models'][m][g] = r
            lines.append(f'| {m} | {g} | {r["n"]} | {ra:.3f} ({f(r["a_minus_const"], ci["ac"])}) | '
                         f'{rb:.3f} ({f(r["b_minus_const"], ci["bc"])}) | {f(rb - ra, ci["d"])} | {r["verdict"]} |')
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / 'common_comparison.json').write_text(json.dumps(out, indent=1))
    (a.out / 'COMMON_COMPARISON.md').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()

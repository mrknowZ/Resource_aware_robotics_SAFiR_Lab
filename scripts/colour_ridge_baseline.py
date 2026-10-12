#!/usr/bin/env python3
"""Ridge regression on seven colour statistics -- the baseline a deep model must beat.

Why this exists: on the 2026-09-20 dataset a seven-feature linear model reached
Spearman rho = +0.347 against DINOv2's +0.174, and was the only model matching
the constant predictor's MAE. At roughly 0.4-1 m effective ground resolution the
Cesium tiles carry almost no texture, but terrain CLASS is still visible as
colour, and colour is what actually correlates with roughness here. A deep model
that does not beat this is not demonstrating terrain awareness.

That result was produced ad hoc and never saved as code, so it could not be
re-run against the corrected dataset. This is that code.

Features, all computed on the RGB patch:
    mean R, mean G, mean B
    greenness      g - (r + b) / 2      (vegetation indicator)
    brightness     (r + g + b) / 3
    colour spread  max(channel means) - min(channel means)
    overall std    std of the greyscale patch

Ridge alpha is chosen on the validation split; the test split is touched once.
Spearman is computed directly from ranks so scipy is not required.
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
from PIL import Image

FEATURES = ['mean_r', 'mean_g', 'mean_b', 'greenness', 'brightness',
            'colour_spread', 'overall_std']


def patch_features(path):
    a = np.asarray(Image.open(path).convert('RGB'), dtype=np.float64) / 255.0
    r, g, b = a[..., 0].mean(), a[..., 1].mean(), a[..., 2].mean()
    grey = a.mean(axis=2)
    return np.array([r, g, b, g - (r + b) / 2.0, (r + g + b) / 3.0,
                     max(r, g, b) - min(r, g, b), grey.std()])


def spearman(x, y):
    """Rank correlation with average ranks for ties."""
    def rank(v):
        order = np.argsort(v, kind='mergesort')
        r = np.empty(len(v), dtype=float)
        r[order] = np.arange(len(v), dtype=float)
        # average tied ranks so a constant prediction does not fake a correlation
        _, inv, cnt = np.unique(v, return_inverse=True, return_counts=True)
        sums = np.zeros(len(cnt)); np.add.at(sums, inv, r)
        return (sums / cnt)[inv]
    a, b = rank(np.asarray(x, float)), rank(np.asarray(y, float))
    a -= a.mean(); b -= b.mean()
    d = np.sqrt((a * a).sum() * (b * b).sum())
    return float((a * b).sum() / d) if d > 0 else 0.0


def ridge_fit(X, y, alpha):
    """Closed-form ridge on standardised features; the intercept is not penalised."""
    Xc = X - X.mean(0)
    A = Xc.T @ Xc + alpha * np.eye(X.shape[1])
    w = np.linalg.solve(A, Xc.T @ (y - y.mean()))
    return w, float(y.mean() - (X.mean(0) @ w))


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('dataset')
    ap.add_argument('output')
    ap.add_argument('--metric', default='Mz', choices=['Mz', 'Momega', 'Mp_sim'])
    add_overwrite_argument(ap); args = ap.parse_args(); guard_outputs([args.output], overwrite=args.overwrite)

    ds = Path(args.dataset).resolve()
    data = json.loads(ds.read_text())
    base = ds.parent
    split = {}
    for s in data['samples']:
        split.setdefault(s['split'], []).append(s)
    for need in ('train', 'test'):
        if not split.get(need):
            raise SystemExit(f'dataset has no {need} split')

    def matrix(rows):
        X = np.array([patch_features(base / r['image']) for r in rows])
        y = np.array([r[args.metric] for r in rows], dtype=float)
        return X, y

    Xtr, ytr = matrix(split['train'])
    Xte, yte = matrix(split['test'])
    mu, sd = Xtr.mean(0), Xtr.std(0)
    sd[sd == 0] = 1.0
    Ztr, Zte = (Xtr - mu) / sd, (Xte - mu) / sd

    if split.get('val'):
        Xva, yva = matrix(split['val'])
        Zva = (Xva - mu) / sd
        grid = [10.0 ** k for k in range(-4, 5)]
        best = min(grid, key=lambda a: float(np.sqrt(np.mean(
            (Zva @ ridge_fit(Ztr, ytr, a)[0] + ridge_fit(Ztr, ytr, a)[1] - yva) ** 2))))
    else:
        best = 1.0

    w, b = ridge_fit(Ztr, ytr, best)
    pred = Zte @ w + b
    const = float(ytr.mean())

    def scores(p):
        p = np.asarray(p, float)
        return {'rmse': float(np.sqrt(np.mean((p - yte) ** 2))),
                'mae': float(np.mean(np.abs(p - yte))),
                'spearman': spearman(p, yte),
                'spread_over_target': float(p.std() / yte.std()) if yte.std() > 0 else 0.0}

    out = {
        'metric': args.metric, 'alpha': best, 'features': FEATURES,
        'n_train': len(ytr), 'n_test': len(yte),
        'dataset': str(ds),
        'ridge': scores(pred),
        'constant': scores(np.full_like(yte, const)),
        'coefficients': dict(zip(FEATURES, w.tolist())),
        'per_feature_spearman_vs_target': {
            f: spearman(Xte[:, i], yte) for i, f in enumerate(FEATURES)},
        # Per-sample test predictions, so folds can be pooled by scripts/loro_cv.py.
        '_pred': pred.tolist(), '_act': yte.tolist(),
        '_patch_ids': [r['patch_id'] for r in split['test']],
    }
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_text(json.dumps(out, indent=2) + '\n')

    print(f"alpha={best:g}  n_train={len(ytr)}  n_test={len(yte)}")
    print(f"{'model':<10}{'RMSE':>9}{'MAE':>9}{'Spearman':>10}{'spread/target':>15}")
    for k in ('ridge', 'constant'):
        s = out[k]
        print(f"{k:<10}{s['rmse']:>9.4f}{s['mae']:>9.4f}{s['spearman']:>10.3f}"
              f"{s['spread_over_target']:>15.2f}")
    print('\nper-feature Spearman vs target:')
    for f, v in sorted(out['per_feature_spearman_vs_target'].items(),
                       key=lambda kv: -abs(kv[1])):
        print(f'  {f:<15}{v:+.3f}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

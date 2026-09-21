"""Shared helpers for the imagery-ceiling investigation.

Reuses the exact Spearman and ridge implementations from
scripts/colour_ridge_baseline.py (copied, not imported, so this directory is
self-contained and scripts/ is never touched) and the run-level rotating
holdout protocol from scripts/loro_cv.py: for each of the 9 runs in turn it is
held out as test, the next run (by sorted run_id) is held out as val (for
ridge alpha selection), and the remaining 7 runs are train. Every sample is
tested exactly once; pooled Spearman is computed over the concatenation of all
9 test folds.
"""
import numpy as np


def spearman(x, y):
    """Rank correlation with average ranks for ties. Same as colour_ridge_baseline.py."""
    def rank(v):
        v = np.asarray(v, float)
        order = np.argsort(v, kind='mergesort')
        r = np.empty(len(v), dtype=float)
        r[order] = np.arange(len(v), dtype=float)
        _, inv, cnt = np.unique(v, return_inverse=True, return_counts=True)
        sums = np.zeros(len(cnt)); np.add.at(sums, inv, r)
        return (sums / cnt)[inv]
    a, b = rank(x), rank(y)
    a -= a.mean(); b -= b.mean()
    d = np.sqrt((a * a).sum() * (b * b).sum())
    return float((a * b).sum() / d) if d > 0 else 0.0


def ridge_fit(X, y, alpha):
    """Closed-form ridge on (already standardised) features; intercept unpenalised."""
    Xc = X - X.mean(0)
    A = Xc.T @ Xc + alpha * np.eye(X.shape[1])
    w = np.linalg.solve(A, Xc.T @ (y - y.mean()))
    return w, float(y.mean() - (X.mean(0) @ w))


ALPHA_GRID = [10.0 ** k for k in range(-4, 5)]


def loro_cv(X, y, run_ids, alpha_grid=None, patch_ids=None):
    """Leave-one-run-out rotating holdout, ridge alpha chosen per fold on a val run.

    Returns dict with pooled out-of-fold Spearman/RMSE/MAE over ALL samples
    (each tested exactly once), the per-fold rows, and n.
    """
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    run_ids = np.asarray(run_ids)
    runs = sorted(set(run_ids.tolist()))
    n_runs = len(runs)
    if n_runs < 3:
        raise ValueError('need >=3 runs for leave-one-run-out')
    grid = alpha_grid or ALPHA_GRID

    pooled_pred = np.full(len(y), np.nan)
    filled = np.zeros(len(y), dtype=bool)
    fold_rows = []

    for i, test_run in enumerate(runs):
        val_run = runs[(i + 1) % n_runs]
        test_idx = np.where(run_ids == test_run)[0]
        val_idx = np.where(run_ids == val_run)[0]
        train_idx = np.where((run_ids != test_run) & (run_ids != val_run))[0]
        if len(test_idx) == 0 or len(train_idx) == 0:
            fold_rows.append({'fold': i, 'test_run': test_run, 'skipped': True})
            continue

        Xtr, ytr = X[train_idx], y[train_idx]
        Xte, yte = X[test_idx], y[test_idx]
        mu, sd = Xtr.mean(0), Xtr.std(0)
        sd[sd == 0] = 1.0
        Ztr, Zte = (Xtr - mu) / sd, (Xte - mu) / sd

        if len(val_idx) > 0:
            Xva, yva = X[val_idx], y[val_idx]
            Zva = (Xva - mu) / sd
            best_alpha, best_rmse = grid[0], np.inf
            for a in grid:
                w, b = ridge_fit(Ztr, ytr, a)
                pred_va = Zva @ w + b
                rmse = float(np.sqrt(np.mean((pred_va - yva) ** 2)))
                if rmse < best_rmse:
                    best_rmse, best_alpha = rmse, a
        else:
            best_alpha = 1.0

        w, b = ridge_fit(Ztr, ytr, best_alpha)
        pred = Zte @ w + b
        pooled_pred[test_idx] = pred
        filled[test_idx] = True

        fold_rows.append({
            'fold': i, 'test_run': test_run, 'val_run': val_run,
            'n_train': int(len(train_idx)), 'n_val': int(len(val_idx)),
            'n_test': int(len(test_idx)), 'alpha': best_alpha,
            'spearman': spearman(pred, yte),
            'rmse': float(np.sqrt(np.mean((pred - yte) ** 2))),
        })

    idx = np.where(filled)[0]
    p, a = pooled_pred[idx], y[idx]
    result = {
        'n': int(len(idx)),
        'n_total': int(len(y)),
        'pooled_spearman': spearman(p, a),
        'pooled_rmse': float(np.sqrt(np.mean((p - a) ** 2))),
        'pooled_mae': float(np.mean(np.abs(p - a))),
        'fold_spearman_mean': float(np.mean([r['spearman'] for r in fold_rows if not r.get('skipped')])),
        'fold_spearman_std': float(np.std([r['spearman'] for r in fold_rows if not r.get('skipped')])),
        'fold_spearman_min': float(np.min([r['spearman'] for r in fold_rows if not r.get('skipped')])),
        'fold_spearman_max': float(np.max([r['spearman'] for r in fold_rows if not r.get('skipped')])),
        'folds': fold_rows,
    }
    if patch_ids is not None:
        patch_ids = np.asarray(patch_ids)
        result['_pooled_pred'] = {str(pid): float(pr) for pid, pr in zip(patch_ids[idx], p)}
    return result


def load_dataset(path):
    import json
    from pathlib import Path
    ds = Path(path).resolve()
    data = json.loads(ds.read_text())
    return data, ds.parent

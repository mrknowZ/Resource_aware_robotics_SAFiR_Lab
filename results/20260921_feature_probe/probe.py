#!/usr/bin/env python3
"""Linear probes on the cached frozen features (see extract_features.py).

Two questions, both under run-level leave-one-run-out (LORO) cross-validation
identical in spirit to scripts/loro_cv.py: rotate the held-out run over all 9
runs so every sample is tested exactly once; the pooled out-of-fold metric
(computed over the concatenated predictions from all folds) is the headline
number, and per-fold values show the fold-to-fold spread.

  1. Ridge regression: frozen features -> Mz.  Feature sets compared:
     dino2_cls, dino2_mean, dino2_cls+mean (concat), dino3 equivalents,
     colour7 (scripts/colour_ridge_baseline.py's 7 features), raw_pixels192
     (8x8x3 downsample control).
  2. Ridge classifier (linear least-squares on a +-1 target, thresholded at 0):
     frozen features -> vegetation-proxy class (greenness split at the
     dataset-wide median). Same feature sets, same LORO protocol. Reports
     accuracy and AUC (Mann-Whitney rank formula, no sklearn/scipy needed).

Ridge fit and Spearman helpers are imported directly from
scripts/colour_ridge_baseline.py (read-only) rather than reimplemented, per
the task's instruction to reuse them.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
sys.path.insert(0, str(REPO_ROOT))

from scripts.colour_ridge_baseline import ridge_fit, spearman  # noqa: E402

FEATURES_DIR = HERE / 'features'
OUT_DIR = HERE
ALPHA_GRID = [10.0 ** k for k in range(-4, 7)]  # 1e-4 .. 1e6; high-dim features need more reg headroom


def load_all():
    d = {}
    for name in ['dino2_cls', 'dino2_mean', 'dino3_cls', 'dino3_mean',
                 'colour7', 'raw_pixels192']:
        d[name] = np.load(FEATURES_DIR / f'{name}.npy').astype(np.float64)
    d['dino2_concat'] = np.hstack([d['dino2_cls'], d['dino2_mean']])
    d['dino3_concat'] = np.hstack([d['dino3_cls'], d['dino3_mean']])
    d['Mz'] = np.load(FEATURES_DIR / 'Mz.npy')
    d['greenness'] = np.load(FEATURES_DIR / 'greenness.npy')
    d['run_id'] = np.load(FEATURES_DIR / 'run_id.npy', allow_pickle=True)
    d['patch_id'] = np.load(FEATURES_DIR / 'patch_id.npy', allow_pickle=True)
    return d


def loro_folds(run_id):
    runs = sorted(set(run_id.tolist()))
    folds = []
    for i, test_run in enumerate(runs):
        val_run = runs[(i + 1) % len(runs)]
        test_mask = run_id == test_run
        val_mask = run_id == val_run
        train_mask = ~test_mask & ~val_mask
        folds.append({'test_run': test_run, 'val_run': val_run,
                      'train': train_mask, 'val': val_mask, 'test': test_mask})
    return folds


def standardize(Xtr, *others):
    mu, sd = Xtr.mean(0), Xtr.std(0)
    sd = np.where(sd == 0, 1.0, sd)
    return [(X - mu) / sd for X in (Xtr,) + others]


def ridge_regression_loro(X, y, run_id):
    """Returns dict with per-fold spearman/rmse and pooled out-of-fold spearman."""
    folds = loro_folds(run_id)
    pooled_pred = np.full(len(y), np.nan)
    per_fold = []
    for f in folds:
        Xtr, ytr = X[f['train']], y[f['train']]
        Xva, yva = X[f['val']], y[f['val']]
        Xte, yte = X[f['test']], y[f['test']]
        Ztr, Zva, Zte = standardize(Xtr, Xva, Xte)

        def val_rmse(alpha):
            w, b = ridge_fit(Ztr, ytr, alpha)
            p = Zva @ w + b
            return float(np.sqrt(np.mean((p - yva) ** 2)))

        best_alpha = min(ALPHA_GRID, key=val_rmse)
        w, b = ridge_fit(Ztr, ytr, best_alpha)
        pred = Zte @ w + b
        pooled_pred[np.where(f['test'])[0]] = pred
        fold_rho = spearman(pred, yte)
        per_fold.append({'test_run': f['test_run'], 'n_train': len(ytr), 'n_val': len(yva),
                          'n_test': len(yte), 'alpha': best_alpha, 'spearman': fold_rho,
                          'rmse': float(np.sqrt(np.mean((pred - yte) ** 2)))})
    assert not np.isnan(pooled_pred).any()
    pooled_rho = spearman(pooled_pred, y)
    fold_rhos = np.array([f['spearman'] for f in per_fold])
    return {'pooled_spearman': pooled_rho, 'per_fold': per_fold,
            'fold_spearman_mean': float(fold_rhos.mean()), 'fold_spearman_std': float(fold_rhos.std()),
            'fold_spearman_min': float(fold_rhos.min()), 'fold_spearman_max': float(fold_rhos.max()),
            'n': len(y)}


def auc_score(scores, labels01):
    scores = np.asarray(scores, float); labels01 = np.asarray(labels01, int)
    n1 = int(labels01.sum()); n0 = len(labels01) - n1
    if n1 == 0 or n0 == 0:
        return float('nan')
    order = np.argsort(scores, kind='mergesort')
    ranks = np.empty(len(scores), dtype=float)
    ranks[order] = np.arange(1, len(scores) + 1)
    _, inv, cnt = np.unique(scores, return_inverse=True, return_counts=True)
    sums = np.zeros(len(cnt)); np.add.at(sums, inv, ranks)
    avg_ranks = (sums / cnt)[inv]
    sum_pos = avg_ranks[labels01 == 1].sum()
    return float((sum_pos - n1 * (n1 + 1) / 2.0) / (n1 * n0))


def ridge_classifier_loro(X, label01, run_id):
    """Linear least-squares classifier: fit ridge_fit on a +-1 target, threshold
    the decision function at 0. Alpha chosen on the validation run by accuracy."""
    y_pm1 = np.where(label01 == 1, 1.0, -1.0)
    folds = loro_folds(run_id)
    pooled_score = np.full(len(label01), np.nan)
    per_fold = []
    for f in folds:
        Xtr, ytr = X[f['train']], y_pm1[f['train']]
        Xva, yva01 = X[f['val']], label01[f['val']]
        Xte, yte01 = X[f['test']], label01[f['test']]
        Ztr, Zva, Zte = standardize(Xtr, Xva, Xte)

        def val_acc(alpha):
            w, b = ridge_fit(Ztr, ytr, alpha)
            pred = ((Zva @ w + b) > 0).astype(int)
            return float((pred == yva01).mean())

        best_alpha = max(ALPHA_GRID, key=val_acc)
        w, b = ridge_fit(Ztr, ytr, best_alpha)
        score = Zte @ w + b
        pooled_score[np.where(f['test'])[0]] = score
        pred = (score > 0).astype(int)
        acc = float((pred == yte01).mean())
        fold_auc = auc_score(score, yte01)
        per_fold.append({'test_run': f['test_run'], 'n_train': len(ytr), 'n_test': len(yte01),
                          'alpha': best_alpha, 'accuracy': acc, 'auc': fold_auc,
                          'n_pos_test': int(yte01.sum())})
    assert not np.isnan(pooled_score).any()
    pooled_pred = (pooled_score > 0).astype(int)
    pooled_acc = float((pooled_pred == label01).mean())
    pooled_auc = auc_score(pooled_score, label01)
    accs = np.array([f['accuracy'] for f in per_fold])
    aucs = np.array([f['auc'] for f in per_fold if not np.isnan(f['auc'])])
    return {'pooled_accuracy': pooled_acc, 'pooled_auc': pooled_auc, 'per_fold': per_fold,
            'fold_accuracy_mean': float(accs.mean()), 'fold_accuracy_std': float(accs.std()),
            'fold_auc_mean': float(aucs.mean()) if len(aucs) else float('nan'),
            'fold_auc_std': float(aucs.std()) if len(aucs) else float('nan'),
            'n': len(label01), 'n_pos': int(label01.sum()), 'n_neg': int(len(label01) - label01.sum())}


def main():
    d = load_all()
    y = d['Mz']; run_id = d['run_id']
    label01 = (d['greenness'] > np.median(d['greenness'])).astype(int)

    feature_sets = ['dino2_cls', 'dino2_mean', 'dino2_concat',
                     'dino3_cls', 'dino3_mean', 'dino3_concat',
                     'colour7', 'raw_pixels192']

    print('=== 1. Ridge regression -> Mz, LORO-CV (pooled out-of-fold Spearman) ===')
    reg_results = {}
    for name in feature_sets:
        r = ridge_regression_loro(d[name], y, run_id)
        reg_results[name] = r
        print(f"  {name:<14} dim={d[name].shape[1]:<4} pooled_rho={r['pooled_spearman']:+.3f}  "
              f"fold_mean={r['fold_spearman_mean']:+.3f}+-{r['fold_spearman_std']:.3f}  "
              f"range=[{r['fold_spearman_min']:+.3f},{r['fold_spearman_max']:+.3f}]")

    print('\n=== 2. Ridge classifier -> vegetation-proxy class (greenness>median), LORO-CV ===')
    print(f"  label: n_pos={int(label01.sum())} n_neg={int(len(label01)-label01.sum())} (median split, n={len(label01)})")
    cls_results = {}
    for name in feature_sets:
        r = ridge_classifier_loro(d[name], label01, run_id)
        cls_results[name] = r
        print(f"  {name:<14} dim={d[name].shape[1]:<4} pooled_acc={r['pooled_accuracy']:.3f}  "
              f"pooled_auc={r['pooled_auc']:.3f}  fold_acc={r['fold_accuracy_mean']:.3f}+-{r['fold_accuracy_std']:.3f}  "
              f"fold_auc={r['fold_auc_mean']:.3f}+-{r['fold_auc_std']:.3f}")

    (OUT_DIR / 'regression_results.json').write_text(json.dumps(reg_results, indent=2) + '\n')
    (OUT_DIR / 'classification_results.json').write_text(json.dumps(cls_results, indent=2) + '\n')
    print(f"\nwrote {OUT_DIR / 'regression_results.json'}")
    print(f"wrote {OUT_DIR / 'classification_results.json'}")


if __name__ == '__main__':
    main()

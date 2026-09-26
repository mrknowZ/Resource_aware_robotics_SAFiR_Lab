# 20260924_figures — figures of the Cesium test rounds

**Date:** 2026-09-24 · **Status: figures of null results.** They illustrate that no model beats the constant
predictor, and why; they add no new result.

## What was run

```bash
.venv-terrain/bin/python scripts/plot_round_results.py results/20260924_figures
```

(project venv: the script's docstring says system matplotlib is broken against NumPy 2). It reads the
`bootstrap_summary.json` and per-fold predictions of `../20260924_cesium10_eval/`,
`../20260924_round2_eval_by_run/` and `../20260924_round2_eval_by_area/`, and
`../20260924_round2_dataset/dataset/dataset.json`.

## Contents

| File | What it shows (from the script's docstring) |
|---|---|
| `1_error_vs_constant.png` | RMSE and MAE of each model minus the constant, with 95 % cluster-bootstrap intervals, for the three tests |
| `2_predicted_vs_actual.png` | round 2, leave-one-run-out, seed-averaged predictions against the measured Mz |
| `3_why_label_varies.png` | Mz of every round-2 sample, grouped by run and surface |

All three files are tracked in git. The numbers behind them are in the three evaluation folders' README.md and
BOOTSTRAP.md files. Cited by `docs/status/PROJECT_STATUS_2026-09-24.md`.

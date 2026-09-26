# 20260921_label_analysis — how predictable is the Mz label?

**Date:** 2026-09-21 · **Status: exploratory label diagnostics.** Offline. Its "ρ ceiling ≥ 0.96" is a loose
bound (51 pairs, sensitive to 2 outliers), and `docs/status/ISSUE_RESOLUTION_20260921.md` adds that overlapping
nearby label windows do not establish an independent repeatability ceiling. Full write-up:
[RESULTS.md](RESULTS.md).

## What was run

`analyze_label_predictability.py` (in this folder; system `python3`, numpy 2.2.6, scipy 1.15.3 per the
write-up) on `../20260921_dataset_rebuild_corrected/dataset/dataset.json` (167 samples, 9 runs): variance
decomposition by run, confounding with speed/yaw rate/route progress, spatial structure (semivariogram, k-NN on
position), and a label noise floor from consecutive samples.

## Headline numbers (copied from RESULTS.md)

- **ICC(1) = 0.087**: 12.1 % of Mz variance between runs, 87.9 % within runs; ≈ 0 once one outlier run is
  removed.
- **Not driven by speed:** Spearman(Mz, speed) ≈ 0.01 pooled and within-run (p = 0.90). A pooled correlation
  with |yaw rate| (0.175) collapses to 0.033 within-run. Mz does drift with route progress (ρ ≈ 0.26–0.30).
- **Position alone:** k = 5 nearest-neighbour on (x, y), leave-one-run-out: ρ = 0.258 (p = 0.0008), but RMSE
  0.176 is worse than the training-mean baseline (0.152).
- **Noise floor:** consecutive 1 m pairs differ by a median 0.0029 in Mz (≈ 2 % of its SD); implied ceiling
  ρ ≈ 0.96 (conservative), 0.998–1.0 (robust).

## Contents

| File | What it is |
|---|---|
| `RESULTS.md` | write-up |
| `analyze_label_predictability.py` | the analysis script |
| `results.json` | raw numeric output |

All files tracked in git.

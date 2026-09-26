# 20260924_round2_eval_by_area — Cesium round 2, leave-one-area-out (null result)

**Date:** 2026-09-24 · **Status: NULL RESULT.** No model beats the constant (training-mean) predictor when a
whole area is held out. This folder has no `RESULTS.md` of its own: the write-up is
`../20260924_round2_eval_by_run/RESULTS.md` ("Leave-one-area-out" table); the intervals are in
[BOOTSTRAP.md](BOOTSTRAP.md).

## What was run

`scripts/loro_cv.py` on `../20260924_round2_dataset_by_area/dataset.json` (the 120 round-2 samples with
`run_id` replaced by area: yard, north, se, sw), 4 folds, seeds 0/1/2, 40 epochs, CUDA, target `Mz`, same
models and ResNet18 weights as the by-run test. Then `scripts/bootstrap_eval.py`, 3000 resamples.
`protocol.json` records the dataset sha256 (`0b01e4d7…`, matches the file on disk).

## Headline numbers (copied from BOOTSTRAP.md)

| Model | RMSE − constant [95 % CI] | MAE − constant [95 % CI] | pooled ρ [95 % CI] |
|---|---|---|---|
| ResNet18 | +0.00436 [−0.00564, +0.03464] | **+0.01462 [+0.00354, +0.03183]** | −0.030 [−0.40, +0.50] |
| DINOv2 | +0.00568 [−0.00512, +0.03355] | **+0.01843 [+0.00697, +0.03341]** | −0.132 [−0.51, +0.35] |
| DINOv3 | +0.01496 [−0.00305, +0.05768] | **+0.03246 [+0.00881, +0.05822]** | −0.105 [−0.57, +0.52] |
| Colour ridge | −0.00395 [−0.01478, +0.00080] | −0.00518 [−0.01627, +0.00033] | −0.099 [−0.24, +0.18] |

Constant predictor: RMSE 0.14207, MAE 0.07569, pooled ρ −0.141. `learned?` = no for every model. ResNet18,
DINOv2 and DINOv3 are significantly worse than the constant on MAE. The colour ridge's point estimates are below
the constant but both intervals include zero, so it did not learn anything either.

With only 4 areas the bootstrap resamples 4 clusters; `BOOTSTRAP.md`'s heading says "4 runs" — they are the
4 areas.

## Contents

| Item | What it is | In git |
|---|---|---|
| `BOOTSTRAP.md`, `bootstrap_summary.json` | cluster-bootstrap intervals | yes |
| `loro_summary.json` | per-fold and pooled metrics; `status: evaluation_complete_not_evidence_of_model_skill` | yes |
| `protocol.json` | frozen protocol and hashes | yes |
| `fold_0_north/`, `fold_1_se/`, `fold_2_sw/`, `fold_3_yard/` | one fold per held-out area: copied dataset and patches, checkpoints, predictions, logs, `ridge.json` | no (local only) |

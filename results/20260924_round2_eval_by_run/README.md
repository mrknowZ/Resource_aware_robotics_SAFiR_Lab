# 20260924_round2_eval_by_run — Cesium round 2, leave-one-run-out (null result, explained)

**Date:** 2026-09-24 · **Status: NULL RESULT.** No model predicts vibration better than the constant
(training-mean) predictor, and in this simulator a predictor given each patch's *true surface type* does not
either. Full write-up (also covering the by-area test): [RESULTS.md](RESULTS.md); intervals:
[BOOTSTRAP.md](BOOTSTRAP.md).

## What was run

`scripts/loro_cv.py` on `../20260924_round2_dataset/` (120 samples, 9 runs, 5 surfaces), 9 folds, seeds 0/1/2,
40 epochs, CUDA, target `Mz`; ResNet18 from ImageNet weights (`models/pretrained/resnet18_imagenet1k_v1.pth`),
DINOv2 and DINOv3 frozen, colour ridge, constant. Then `scripts/bootstrap_eval.py`, 3000 cluster-by-run
resamples. `protocol.json` records the dataset sha256 (`573a9631…`, matches the file on disk). Git commit
`ab582cc` + uncommitted working tree (write-up).

## Headline numbers (copied from RESULTS.md / BOOTSTRAP.md)

| Model | RMSE − constant [95 % CI] | MAE − constant [95 % CI] | pooled ρ [95 % CI] |
|---|---|---|---|
| ResNet18 (ImageNet) | +0.016 [−0.012, +0.065] | +0.026 [−0.005, +0.062] | −0.18 [−0.45, +0.15] |
| DINOv2 | +0.019 [−0.009, +0.066] | **+0.035 [+0.008, +0.065]** | −0.12 [−0.32, +0.20] |
| DINOv3 | +0.015 [−0.010, +0.060] | **+0.039 [+0.019, +0.062]** | −0.12 [−0.36, +0.18] |
| Colour ridge | +0.004 [−0.002, +0.014] | +0.004 [−0.005, +0.016] | −0.24 [−0.52, +0.21] |

Constant predictor: RMSE 0.13509, MAE 0.07100, pooled ρ −0.144. `learned?` = no for every model; DINOv2 and
DINOv3 are significantly **worse** than the constant on MAE.

Diagnosis (write-up): surface-type oracle RMSE − constant +0.0015, 95 % CI [−0.017, +0.040]; 85 % of label
variance lies within runs. The vibration follows local irregularities of the Cesium collision mesh, which the
image cannot show. Stage 4 (path planning) was skipped, as the plan's gate requires.

## Contents

| Item | What it is | In git |
|---|---|---|
| `RESULTS.md` | write-up for both round-2 tests: data, exclusions (NO1, SW1, SW4), results, fixes | yes |
| `BOOTSTRAP.md`, `bootstrap_summary.json` | cluster-bootstrap intervals | yes |
| `loro_summary.json` | per-fold and pooled metrics; `status: evaluation_complete_not_evidence_of_model_skill` | yes |
| `protocol.json` | frozen protocol and hashes | yes |
| `fold_<i>_<run>/` (9: NO2, NO4, SE1, SE2, SW2, SW5, YD2, YD3, YD4) | one fold each: copied dataset and patches, per-model/seed checkpoints (`_tr/`), predictions and metrics (`_ev/`), logs, `ridge.json` | no (local only, ~1.2 GB) |

## Related

`../20260924_round2_eval_by_area/` (same data, areas held out), `../20260924_figures/`,
`docs/plans/TESTING_PLAN_ROUND2.md`, `docs/status/PROJECT_STATUS_2026-09-24.md`.

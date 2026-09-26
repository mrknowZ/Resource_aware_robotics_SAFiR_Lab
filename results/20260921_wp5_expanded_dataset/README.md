# 20260921_wp5_expanded_dataset — WP5 comparison on 167 samples, 3 seeds (no terrain awareness)

**Date:** 2026-09-21 · **Status: effectively a null result; exploratory; measured through a 3 m
misregistration.** DINOv2 and DINOv3 beat the constant predictor on RMSE, and the write-up itself explains that
this is a calibration artefact, not terrain awareness: every model is worse than the constant on MAE, the DINO
predictions are nearly constant, and rank correlation is zero or negative. Later the same day the patches of
this dataset were found to be ~3 m away from the ground their labels were measured on, in 167 of 167 samples
(`../20260921_homography_alignment_check/RESULTS.md`: "the current numbers in
`results/20260921_wp5_expanded_dataset/` should be treated as measured through the misregistration").
Full write-up: [RESULTS.md](RESULTS.md).

## What was run

Dataset built in this folder from 8 archived autonomous-avoid captures, run-level splits (train 104 / val 23 /
test 40), 2 m patches, label band 1–30 Hz, speed variation ≤ 0.20 (`import_config.json`, `comparison.json`).
ResNet18 (**random initialisation**, not the paper's pretrained baseline), DINOv2 ViT-S/14 and DINOv3 ViT-S/16
frozen; seeds 0/1/2, 40 epochs, CPU, target Mz. Supersedes `../20260920_wp5_three_way_comparison/`.

## Headline numbers (copied from RESULTS.md; 40 test patches, ± = SD over 3 seeds)

| Model | RMSE | MAE | RMSE vs constant |
|---|---|---|---|
| constant predictor | 0.3017 | 0.1453 | — |
| DINOv2 (frozen ViT-S/14) | 0.2879 ± 0.0059 | 0.1672 ± 0.0143 | −4.6 % |
| DINOv3 (frozen ViT-S/16) | 0.2914 ± 0.0013 | 0.1836 ± 0.0044 | −3.4 % |
| ResNet18 (random init) | 0.3305 ± 0.0268 | 0.2088 ± 0.0256 | +9.5 % |

Why this is not terrain awareness (write-up): MAE worse than the constant for all models; prediction SD ÷ target
SD 0.092 (DINOv2) and 0.090 (DINOv3); Spearman ρ −0.052 (ResNet18), +0.174 (DINOv2), −0.085 (DINOv3); the models
order two test runs differing 5× in roughness correctly in 4 of 9 model-seed cases. The RMSE margin comes from
the train/test mean shift (0.0554 → 0.1440).

## Contents

| Item | What it is | In git |
|---|---|---|
| `RESULTS.md`, `comparison.json` | write-up and summary numbers | yes |
| `import_config.json` | pipeline configuration used to build the dataset | yes |
| `dataset/` | `dataset.json` (`domain: synthetic`, 167 samples) + patches | yes |
| `<model>_s<seed>_train/` (9) | `config.json`, `training.json`, `validation.svg`, `best.pt` | yes except `best.pt` |
| `<model>_s<seed>_eval/` (9) | `metrics.json`, `predictions.json` | yes |
| `figures/` | comparison figures | yes |
| `logs/` | train/eval logs per model and seed | no (`*.log` ignored) |

Experiment record: `experiments/20260921_wp5_expanded_dataset/experiment.md`.

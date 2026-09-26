# 20260920_wp5_three_way_comparison — first ResNet18 / DINOv2 / DINOv3 comparison (null, preliminary)

**Date:** 2026-09-20 · **Status: NULL RESULT, preliminary** (`comparison.json`:
`classification: single_seed_preliminary`). No model beats the constant predictor. Superseded by
`../20260921_wp5_expanded_dataset/`. Exploratory: built with the import path that had the per-vehicle frame bug,
so its patches are misregistered by ~3 m (`../20260921_SYNTHESIS.md` §4, "every patch in the 2026-09-20
dataset was sampled 3 m from the ground its label was measured on"). Full write-up: [RESULTS.md](RESULTS.md).

**The data is simulated.** `dataset/dataset.json` labels all 125 samples `domain: "real"`, and the write-up's
title says "real HERCULES data" (apparently meant as "not fixture data"; unverified). These are HERCULES
simulator captures, not real-robot data. The importer was later changed so that it cannot label HERCULES data
as real (`docs/status/ISSUE_RESOLUTION_20260921.md`).

## What was run

125 samples from three 2026-09-20 autonomous-avoid captures, one per split: train 73
(`20260920_202904`), val 17 (`20260920_205044`), test 35 (`20260920_210552`). Single seed (0), 40 epochs, CPU,
target Mz. ResNet18 from **random initialisation** (not the paper's pretrained baseline); DINOv2 ViT-S/14 and
DINOv3 ViT-S/16 frozen. Deviation stated in the write-up: `max_speed_variation_fraction` 0.25 instead of the
paper's 0.15.

## Headline numbers (copied from RESULTS.md; held-out test, n = 35)

| Model | RMSE | MAE | vs constant (as written) |
|---|---|---|---|
| constant predictor | 0.07650 | 0.02855 | — |
| DINOv2 (frozen ViT-S/14) | 0.07698 | 0.04872 | −0.6 % |
| DINOv3 (frozen ViT-S/16) | 0.07766 | 0.04724 | −1.5 % |
| ResNet18 (random init) | 0.10732 | 0.06198 | −40 % |

In this table a negative "vs constant" means *worse* than the constant (every model's RMSE and MAE are higher
than the constant's). The next comparison's write-up (`../20260921_wp5_expanded_dataset/RESULTS.md`) gives
two different figures for how concentrated this test error was: "worst point's share of sq. error 61.6 %" in its
table, and "90 % of its test error came from a single point" in its text.

## Contents

| Item | What it is | In git |
|---|---|---|
| `RESULTS.md`, `comparison.json`, `artifact_inventory.json` | write-up, summary numbers, file inventory | yes |
| `dataset/` | merged `dataset.json` + 125 patch PNGs | yes |
| `import_configs/` | `final_train.json`, `final_val.json`, `final_test.json` — pipeline configs per split | yes |
| `<model>_Mz_train/` (resnet18, dinov2, dinov3) | `config.json`, `training.json`, `best.pt` | yes except `best.pt` (local only) |
| `<model>_Mz_eval/` | `metrics.json`, `predictions.json` | yes |
| `figures/` | `fig_error_comparison`, `fig_pred_vs_actual` (PNG + PDF) | yes |

The "Layout" block in RESULTS.md names `models/<m>/` and `evaluations/<m>/`; the folders on disk are
`<model>_Mz_train/` and `<model>_Mz_eval/`. Raw captures: the three `experiments/20260920_*_autonomous_avoid_capture/`
folders above (tracked with Git LFS). Experiment record: `experiments/20260920_wp5_three_way_comparison/`.

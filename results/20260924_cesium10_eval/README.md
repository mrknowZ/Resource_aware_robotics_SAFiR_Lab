# 20260924_cesium10_eval — Cesium round 1 evaluation (null result, exploratory)

**Date:** 2026-09-24 · **Status: NULL RESULT, exploratory.** No model predicts the vibration label better
than the constant (training-mean) predictor. The dataset fails its own acceptance bar (≥ 10 samples per run;
it has 3–8), so the result is exploratory. Full write-up: [RESULTS.md](RESULTS.md); intervals:
[BOOTSTRAP.md](BOOTSTRAP.md).

## What was run

Leave-one-run-out cross-validation (`scripts/loro_cv.py`), 10 folds, 57 samples, 3 seeds (0, 1, 2),
40 epochs, CUDA, target `Mz`. Models: ResNet18 initialised from ImageNet
(`models/pretrained/resnet18_imagenet1k_v1.pth`), DINOv2 ViT-S/14 and DINOv3 ViT-S/16 frozen with a regression
head, a 7-feature colour ridge, and the constant. Then `scripts/bootstrap_eval.py` (3000 cluster-by-run
resamples). Dataset: `../20260924_cesium10_dataset/` (sha256 `e5119347…` in `protocol.json`, matches the
file on disk). Simulator: HERCULES, UE 5.2.1 + Cosys-AirSim, `/Game/CityMapCalibrated`, Cesium tiles.

## Headline numbers (copied from RESULTS.md and BOOTSTRAP.md)

| Model | Pooled ρ | RMSE | vs constant | MAE | vs constant |
|---|---|---|---|---|---|
| Constant (training mean) | −0.498 | 0.0074 | — | 0.0048 | — |
| ResNet18, ImageNet init | −0.113 | 0.0074 | −0.5 % | 0.0052 | +9.6 % |
| DINOv2, frozen | −0.220 | 0.0081 | +9.9 % | 0.0062 | +29.1 % |
| DINOv3, frozen | −0.109 | 0.0093 | +25.6 % | 0.0075 | +57.3 % |
| Colour ridge (7 features) | −0.280 | 0.0077 | +4.0 % | 0.0052 | +8.0 % |

Bootstrap: every RMSE-minus-constant interval includes zero; **DINOv2 and DINOv3 are significantly worse than
the constant on MAE** (MAE − constant +0.00138 [+0.00031, +0.00264] and +0.00274 [+0.00042, +0.00471]).
`learned?` = no for every model. The constant's negative ρ is an artefact of leave-one-run-out (it predicts
the mean of the *other* runs).

Note: RESULTS.md (from `loro_summary.json`, metrics averaged over seeds) and BOOTSTRAP.md (seed-averaged
predictions) give slightly different pooled values, e.g. constant ρ −0.498 vs −0.475, DINOv2 −0.220 vs −0.252.
Both are in the files; neither changes the verdict.

## Contents

| Item | What it is | In git |
|---|---|---|
| `RESULTS.md` | write-up: data per run, deviations from the paper, simulator defects fixed | yes |
| `BOOTSTRAP.md`, `bootstrap_summary.json` | cluster-bootstrap intervals | yes |
| `loro_summary.json` | per-fold and pooled metrics; `status: evaluation_complete_not_evidence_of_model_skill` | yes |
| `protocol.json` | frozen protocol: dataset, weights and source hashes | yes |
| `fold_<i>_<run>/` (10: R01 … R17) | one fold each, held-out run in the name: copied `dataset.json` + `patches/`, `<model>_s<seed>_tr/` (checkpoint, config, training curve), `<model>_s<seed>_ev/` (`metrics.json`, `predictions.json`), train/evaluate logs, `ridge.json` | no (local only) |

## Related

- Captures: listed in `experiments/20260924_cesium10{c,d,g}_session/session.json`; see `experiments/INDEX.md`.
- The same test on a 5 m patch dataset with the robot inside some patches was aborted and kept as
  `../20260924_cesium10_eval_INVALID_robot_in_patch/`.
- Plan: `docs/plans/CESIUM_10RUN_TEST_PLAN.md`. Figures: `../20260924_figures/`.

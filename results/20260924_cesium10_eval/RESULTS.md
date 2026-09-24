# Cesium 10-run test — null result, exploratory

**Date:** 2026-09-24 · **Git commit:** `ab582cc` + uncommitted working tree (62 paths)
· **Simulator:** HERCULES, UE 5.2.1 + Cosys-AirSim, standalone `-game`
· **Map:** `/Game/CityMapCalibrated`, `Cesium3DTileset_0` only (Google Photorealistic 3D Tiles, ion 2275207)
· **Robots:** CPHusky + SimpleFlight drone (10 m AGL, 4 m lead, glide mode)
· **Hardware:** RTX PRO 6000 Blackwell (97.9 GB), 48 CPU threads, 125 GB RAM
· **Plan:** `docs/plans/CESIUM_10RUN_TEST_PLAN.md`

## Verdict

**No model predicts the vibration label better than a constant.** Every pooled
Spearman ρ is negative; no deep model beats the constant predictor on RMSE or
MAE. This repeats the 2026-09-21 Cesium finding on independent captures under
corrected conditions.

**Status: exploratory.** The dataset fails the plan's acceptance bar of ≥ 10
samples per run (it has 3–8). The result is reported, not tuned away.

## Result

Leave-one-run-out, 10 folds, 57 samples, each tested exactly once; 3 seeds,
40 epochs; ResNet18 initialised from ImageNet (`models/pretrained/resnet18_imagenet1k_v1.pth`,
sha256 recorded in `protocol.json`). CIs are approximate (Fisher z, n = 57).

| Model | Pooled ρ | ≈95% CI | RMSE | vs constant | MAE | vs constant |
|---|---|---|---|---|---|---|
| **Constant** (training mean) | −0.498 | [−0.67, −0.27] | **0.0074** | — | **0.0048** | — |
| ResNet18, ImageNet init | −0.113 | [−0.36, +0.15] | 0.0074 | −0.5% | 0.0052 | +9.6% |
| DINOv2, frozen | −0.220 | [−0.45, +0.04] | 0.0081 | +9.9% | 0.0062 | +29.1% |
| DINOv3, frozen | −0.109 | [−0.36, +0.16] | 0.0093 | +25.6% | 0.0075 | +57.3% |
| Colour ridge (7 features) | −0.280 | [−0.50, −0.02] | 0.0077 | +4.0% | 0.0052 | +8.0% |

Per-fold ρ ranges from −0.83 to +1.00 on test sets of 3–8 samples: per-fold
numbers are noise at this size and are not interpreted.

**The constant's ρ = −0.50 is an artefact, and it matters.** A leave-one-run-out
constant predicts the mean of the *other* runs, so a run with high Mz gets a
lower prediction. That produces a negative pooled ρ with no image information
at all. The models' negative pooled ρ may partly inherit the same between-run
structure, so pooled ρ on 10 runs is a weak statistic here; RMSE/MAE against the
constant is the fairer comparison, and no model wins it.

## Data

| Run | Surface | Driven | Samples | Genuine IMU updates/s |
|---|---|---|---|---|
| R01 | gravel yard | 22.9 m | 8 | 40.4 |
| R03 | gravel yard | 22.8 m | 8 | 42.6 |
| R04 | gravel → strip → gravel | 18.5 m | 6 | 41.8 |
| R05 | gravel → strip → gravel | 20.0 m | 4 | 37.6 |
| R07 | gravel yard | 16.8 m | 7 | 37.4 |
| R08 | gravel → vegetated edge | 14.6 m | 4 | 36.9 |
| R09 | gravel → road edge | 13.8 m | 3 | 34.2 |
| R11 | gravel yard | 14.9 m | 4 | 33.9 |
| R14 | gravel → vegetated edge | 13.6 m | 5 | 35.2 |
| R17 | gravel yard | 22.8 m | 8 | 43.9 |

Mz spans 0.00007 – 0.047 (≈ 650×); Spearman(Mz, speed) = −0.18. 96 windows were
rejected, mostly for speed varying > ±20% inside the 2.8 s label window.
All 57 patches were checked for the robot (automatic dark-blob scan + visual
contact sheet `../20260924_cesium10_dataset/patch_contact_sheet_all.png`):
none contains it; two flagged R14 patches show a concrete block and its shadow.

## Deviations from the paper and the plan — each measured, each deliberate

| Change | Why |
|---|---|
| **Label band 1–15 Hz** (paper 1–30 Hz) | The CPHusky IMU updates once per rendered frame: ~34–44 genuine updates/s. Content above ~17–22 Hz does not exist in the signal. |
| **IMU rebuilt from genuine updates** at 100 Hz (`--imu-updates-resample-hz`) | 88–90% of logged samples repeat the previous value, and real-time-clock timestamps are irregular. Gaps > 50 ms are never bridged. Raw `imu.txt` untouched. |
| **Patch 5 m, robot clearance 5.0 m** | User's choice of patch. Clearance scales with patch size (2.5 m half-width + 2.5 m robot image radius); 3.5 m let the robot into 4 of 24 patches (dataset attempt 2, kept as INVALID). |
| **Drone-pose bracket 1.2 s** (Husky stays 0.3 s) | Drone poses are logged per image (0.63 s at 2 Hz, 1.10 s at 1 Hz). Held-out test: interpolation error median 3.2 cm, p95 14.6 cm. |
| **R12 (road) excluded, replaced by R17** | R12 failed the IMU gate 3/3 (31.8, 32.6, 32.1 updates/s < 33): location-dependent frame rate. Not retried further. |
| **R05 scored against the final gates** | Captured before the IMU gate was redefined; its session record says "fail" on raw spacing. Under the final gates it passes (37.6 updates/s, tilt p95 7.8°, speed −3%). |
| **Images 2 Hz (runs 1–5), 1 Hz (runs 6–10)** | Tested as a frame-rate fix; it was not the cause, but 1 Hz was kept for the remaining runs. Affects candidate frames only, not labels. |

## Simulator defects found and fixed during this test

1. **Editor background throttling** held play-in-editor at 3.5 fps whenever the
   window was unfocused — physics at 29% of real time. The project set
   `bThrottleCPUWhenNotForeground` under the wrong settings class. Fixed; runs
   then used standalone mode.
2. **`SteppableClock` ran at 0.80× real time** while physics ran at 1.0×, so
   every timestamp compressed time by 20%. Switched to `ScalableClock` 1.0.
3. **Cesium streams no tiles while paused** — launch now uses Unreal time
   dilation (`slomo 0.02`) until the ground loads (`scripts/start_cesium_sim.py`).
4. **Drone orbit (35–45° tilt)** under 20 Hz velocity station-keeping; glide
   mode (one smooth position command per 2 s) gives tilt p95 5–8°.
5. **IMU logger aborted** when the robot moved before its pose self-check; the
   driver now waits for the logger (and runs it unbuffered).

## What this does and does not show

* **Does:** the full pipeline now runs end to end on fresh simulation data with
  verified timing, registration, robot-free patches and physically bounded labels.
* **Does not:** show that aerial imagery predicts roughness here. Cesium
  photogrammetry at 10 m carries colour but not surface texture, and the
  simulated IMU cannot carry the paper's full band. Neither limitation exists
  in real field data.

## Files

`protocol.json` (frozen protocol, dataset and weights hashes) ·
`loro_summary.json` · `fold_*/` (per-fold logs and predictions) ·
dataset `../20260924_cesium10_dataset/` · captures listed in
`experiments/20260924_cesium10{c,d,g}_session/session.json`.

## Bootstrap intervals (added 2026-09-24)

Cluster-by-run bootstrap, `scripts/bootstrap_eval.py` (see `BOOTSTRAP.md`): no model learned anything. RMSE-minus-constant intervals all include zero; **DINOv2 and DINOv3 are significantly worse than the constant on MAE** (intervals entirely above zero). The constant itself has pooled rho -0.475 [-0.74, 0.00] by construction.

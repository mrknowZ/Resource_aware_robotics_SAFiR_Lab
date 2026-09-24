# Round 2 test — null, and now explained

**Date:** 2026-09-24 · **Plan:** `docs/plans/TESTING_PLAN_ROUND2.md`
· **Git commit:** `ab582cc` + uncommitted working tree · **Simulator:** HERCULES,
UE 5.2.1 + Cosys-AirSim, standalone, `CityMapCalibrated`, `Cesium3DTileset_0` only
· **Hardware:** RTX PRO 6000 Blackwell, 48 CPU threads, 125 GB RAM

## Verdict

**No model predicts vibration better than a constant — and in this simulator,
nothing that sees only surface type could.**

1. Leave-one-run-out (9 folds) and leave-one-area-out (4 folds): no model's RMSE
   interval lies below the constant's; **DINOv2 and DINOv3 are significantly
   worse than the constant on MAE** in both tests.
2. **A surface-type oracle** — predicting the training mean Mz of each sample's
   *true* surface — **also fails to beat the constant** (RMSE − constant
   +0.0015, 95% CI [−0.017, +0.040]).
3. **85% of label variance lies within runs** — same surface, same straight line.
   The vibration is driven mostly by local irregularities in the Cesium
   photogrammetry collision mesh, not by what the ground is.

Since surface type is essentially what nadir imagery encodes, the null is a
property of the simulated label, not a failure of the capture or learning
pipeline. **Stage 4 (path-planning test) is skipped**, as the plan's gate requires.

## Data (every stage fixed from round 1)

| Run | Area | Surface | Driven | Samples | Genuine IMU updates/s |
|---|---|---|---|---|---|
| YD2 | yard | gravel | 43.7 m | 18 | 50.4 |
| YD3 | yard | gravel | 39.0 m | 12 | 57.1 |
| YD4 | yard | gravel | 33.3 m | 10 | 48.3 |
| NO2 | north | paved lot | 38.2 m | 18 | 51.1 |
| NO4 | north | grass strip | 36.7 m | 15 | 47.3 |
| SE1 | south-east | mowed grass field | 30.2 m | 19 | 52.7 |
| SE2 | south-east | mowed grass field | 25.0 m | 9 | 43.4 |
| SW2 | south-west | paved road | 38.2 m | 10 | 48.5 |
| SW5 | south-west | paved road | 29.1 m | 9 | 47.4 |

**120 samples** (round 1: 57), 9–19 per run (round 1: 3–8); 7 of 9 runs meet the
≥ 10 bar. Mz 0.00005–0.78; ρ(Mz, speed) = +0.01. All 120 patches robot-free
(automatic scan + contact sheet `../20260924_round2_dataset/patch_contact_sheet_all.png`).

**Excluded, with reasons:** NO1 — placement at the survey edge left the Husky
falling through the world twice (kinematics corrupted, simulator hung).
SW1 — placement refused (no stable ground reading). **SW4 — the drone started the
run on the ground and, climbing, passed ~1 m from the Husky; the Husky IMU shows
a 46 m/s² jolt: probable collision, labels contaminated.**

## Results

Cluster bootstrap by run/area, 3000 resamples (`BOOTSTRAP.md` in each dir).

**Leave-one-run-out** (`results/20260924_round2_eval_by_run`):

| Model | RMSE − constant [95% CI] | MAE − constant [95% CI] | pooled ρ [95% CI] |
|---|---|---|---|
| ResNet18 (ImageNet) | +0.016 [−0.012, +0.065] | +0.026 [−0.005, +0.062] | −0.18 [−0.45, +0.15] |
| DINOv2 | +0.019 [−0.009, +0.066] | **+0.035 [+0.008, +0.065]** | −0.12 [−0.32, +0.20] |
| DINOv3 | +0.015 [−0.010, +0.060] | **+0.039 [+0.019, +0.062]** | −0.12 [−0.36, +0.18] |
| Colour ridge | +0.004 [−0.002, +0.014] | +0.004 [−0.005, +0.016] | −0.24 [−0.52, +0.21] |

**Leave-one-area-out** (`results/20260924_round2_eval_by_area`, 4 areas — coarse):

| Model | RMSE − constant [95% CI] | MAE − constant [95% CI] |
|---|---|---|
| ResNet18 | +0.004 [−0.006, +0.035] | **+0.015 [+0.004, +0.032]** |
| DINOv2 | +0.006 [−0.005, +0.034] | **+0.018 [+0.007, +0.033]** |
| DINOv3 | +0.015 [−0.003, +0.058] | **+0.032 [+0.009, +0.058]** |
| Colour ridge | −0.004 [−0.015, +0.001] | −0.005 [−0.016, +0.000] |

Per-surface Mz (median, IQR): paved lot 0.0009 [0.0002, 0.0083]; grass field
0.0031 [0.0008, 0.0103]; paved road 0.0037 [0.0010, 0.0418]; gravel yard 0.0088
[0.0008, 0.1320]; grass strip 0.0484 [0.0262, 0.0746]. The ordering is plausible;
the spread within each surface dwarfs it.

## Problems found and fixed during round 2

| Problem | Fix |
|---|---|
| Circling between runs | Teleport placement; drive straight lines only |
| Planner read sloping lawns as obstacles (single ground plane) | Morphological-opening ground model |
| Hand-picked road/grass lines 0–1.6 m from obstacles | Automatic route search (`scripts/search_routes.py`) |
| Husky fell through the world when placed where tiles had not streamed | Drone checks stable ground at the destination first; placement under 5% time dilation; landing verified |
| Per-area ground height placed the Husky under the surface (SW2 start was in the yard) | Place 1 m above the ground **measured** under the drone |
| Tall object under a start (NO1: 2 m clearance instead of 10) | Placement refused when ground under the drone < AGL − 3 m |
| Drone left on the ground after recovery | Lift-off check with retries before every placement |
| Drone on the ground at capture start (SW2, SW4) passed the gates | New gate: drone at 7–13 m AGL in ≥ 90% of frames; importer skips frames outside 7–13 m |
| Husky physics asleep at spawn | Wake with a small throttle input |
| 1 Hz images → drone-pose brackets 1.21–1.25 s | Bracket limit 1.3 s (held-out interpolation error at 1.26 s: median 3.2 cm, p95 14.6 cm) |

## What this means

The pipeline is now trustworthy: timing, registration, robot-free patches,
physically bounded labels, leakage-aware evaluation and honest intervals. What
it measures in *this* simulator is a vibration signal set by mesh artefacts that
imagery cannot see. The remaining questions — does aerial imagery predict real
roughness — can only be answered on data where roughness comes from real
surfaces: field captures, or a simulated terrain whose roughness is deliberately
tied to its appearance.

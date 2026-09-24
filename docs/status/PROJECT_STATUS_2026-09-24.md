# Project status — 2026-09-24

## Goal
Reproduce Fortin et al., "UAV-Assisted Self-Supervised Terrain Awareness for
Off-Road Navigation" (ICRA 2025, arXiv 2409.18253), and compare frozen DINOv2 /
DINOv3 features against the paper's ResNet18. Method: a drone hovers ~10 m above
and ~4 m ahead of a ground robot and photographs the ground (nadir); the robot's
IMU measures how rough that ground was. The image patch is the input, the
vibration is the label (Mz = ln(1 + band power of vertical acceleration)). No
human annotation.

## Setup
- **Simulator:** HERCULES = Unreal Engine 5.2.1 + Cosys-AirSim, on Ubuntu 22.04,
  RTX PRO 6000. Terrain: Cesium Google Photorealistic 3D Tiles (photogrammetry).
- **Robots:** Clearpath Husky (simulated) + quadrotor with a 1280×1280, 60° nadir
  camera. Real robots available: Jackal (user), Husky (colleague).
- **Models:** ResNet18 (ImageNet-initialised, fine-tuned), DINOv2 ViT-S/14 and
  DINOv3 ViT-S/16 (frozen, regression head), a 7-feature colour ridge baseline,
  and a constant (training-mean) predictor.
- **Evaluation:** leave-one-run-out and leave-one-area-out cross-validation;
  headline is RMSE/MAE versus the constant, with 95% cluster-bootstrap intervals
  (resampling whole runs).

## What works now
The full pipeline runs end to end and has been verified at each step:
survey the area from 60 m → plan clear straight routes automatically → place the
robot and drone → capture (images, IMU, poses on one real-time clock) → import →
labels and 5 m image patches → dataset with acceptance checks → cross-validation
→ bootstrap intervals. Registration of image patches to the robot's path was
verified live (error 2.96 m → 0.27 m after fixing a coordinate-frame bug).

## Results so far — all null
| Test | Data | Result |
|---|---|---|
| 2026-09-21 Cesium, 2 m patches | 167 samples, 9 runs | pooled ρ +0.012; one average colour predicts as well as the whole patch |
| 2026-09-23 custom landscape | repeat traverses | label highly repeatable (ρ 0.993 between runs) but tracks terrain curvature, not the surface textures painted on it |
| 2026-09-24 round 1, Cesium | 57 samples, 10 runs | no model beats the constant |
| 2026-09-24 round 2, Cesium | 120 samples, 9 runs, 5 surfaces (gravel, paved lot, paved road, grass field, grass strip) | no model beats the constant, by run or by area; DINOv2/DINOv3 significantly **worse** than the constant on MAE |

**Why (diagnosed, round 2):** in this simulator the vibration does not depend on
what the ground looks like. A predictor given each patch's *true surface type*
also fails to beat the constant (RMSE difference +0.0015, 95% CI −0.017 to
+0.040), and 85% of label variance lies within a single run on one surface. The
robot feels bumps and seams of the Cesium photogrammetry collision mesh, which
the aerial image cannot show. DINO scores worse than the constant because ~100
samples and 384-dimensional features let the head fit noise when there is no
signal to learn — not evidence that DINO features are poor in general.

## Deviations from the paper (forced by the simulator)
- Label band **1–15 Hz** instead of 1–30 Hz: the simulated IMU updates only once
  per rendered frame (~40–55 genuine samples/s).
- 5 m patches at 10 m altitude (user's choice; drone altitude limit ~12–14 m).

## Main problems solved (details in docs/knowledge_base/)
Editor throttling to 3.5 fps when unfocused; simulator clock running at 0.8×
real time; robot falling through Cesium ground (fixed with slow-motion launch and
ground checks before placement); drone orbiting at 35–45° tilt (smooth "glide"
commands); robot visible inside image patches (clearance scaled to patch size);
drone on the ground at capture start going undetected (height gate); IMU logger
race; wrong statistics (biased pooled ρ → cluster bootstrap).

## Conclusion
The pipeline is trustworthy; the Cesium simulator cannot answer the research
question because its roughness is not tied to visible surface type.

## Next steps
1. **Real data (priority):** a colleague has drone footage of an outdoor area
   and real Husky IMU recordings; the user can drive a Jackal there. Plan:
   orthomosaic from the footage, register both robots' paths to it, label with
   each robot's IMU, train and test; compare Husky vs Jackal (terrain ranking,
   since the platforms feel the same ground differently).
   Open checks: IMU rates (≥ 60 Hz for 1–30 Hz), positioning accuracy (RTK or
   ground markers — plain GPS error of 2–5 m would misplace 5 m patches), time
   sync, footage date vs drive date, footage altitude and GPS tags.
   First diagnostic on real data: does surface type predict vibration at all?
2. **Simulated positive control:** a terrain whose physical roughness is tied to
   its appearance, to show the method learns when a real signal exists.
3. **Optional:** a realistic Fab environment, only if its roughness is physical
   geometry (rocks/rubble with collision), not just textures.

## Repository
- Code: git tag `stable-2026-09-24` (local, not yet pushed).
- Start page: `docs/CODEBASE_MAP.md`; problems and fixes: `docs/knowledge_base/`.
- Results: `results/20260924_cesium10_eval/`, `results/20260924_round2_eval_by_run/`,
  `results/20260924_round2_eval_by_area/` (each with RESULTS.md or BOOTSTRAP.md);
  figures: `results/20260924_figures/`.

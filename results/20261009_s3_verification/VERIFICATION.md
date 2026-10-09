# Verification of the session-3 data — every frame, every reading, every patch (2026-10-09/10)

**Data:** REAL, Jackal j100_0751. Recording R1 (video `…0016`) and recording R2 (video `…0022`).
**Plan:** `docs/plans/S3_VERIFY_OPTIMIZE_DEPLOY_PLAN_2026-10-09.md`.
**Purpose:** nothing is used for training unless the robot's position, the reading and the patch have been checked
and agree.

## 1. Every frame: is the robot where the odometry says?
`scripts/field/verify_robot_track.py` runs on the every-frame (step 1) robot tracks. For each frame it predicts the
robot's position from odometry, using a leave-one-out local fit (±2 s), and compares it with the robot detected in that
frame.

| Video | Frames | Downward frames with the robot detected | Position error median / p90 / p99 | Heading error median / p90 / p99 | Flagged |
|---|---|---|---|---|---|
| 0016 (R1) | 49 246 | 39 159 | 2.1 / 4.5 / 8.9 cm | 2.0 / 5.3 / 12.5° | 750 (1.9 %) |
| 0022 (R2) | 13 748 | 11 718 | 1.7 / 4.4 / 15.9 cm | 1.6 / 4.2 / 8.0° | 446 (3.8 %) |

- The flags come in clusters of 2–5 s (one bad frame-to-frame homography affects the whole ±2 s chain), not as
  scattered jitter. Heading flags at the gravel → grass crossing (21:34) are consistent with skid-steer slip, where
  odometry yaw lags the true heading.
- The clock was already aligned earlier (from the robot's turns, no drift). This check shows that it holds at every
  frame: a 0.1 s clock error alone would show as about 5 cm along the path.
- Files: `track_check_{0016,0022}_all.{csv,json}`.

## 2. Every reading: do the raw signals support each 1.5 m label?
`scripts/field/verify_label_windows.py` checks all 3 286 label windows (R1 2 763, R2 523).

| Check | R1 | R2 |
|---|---|---|
| IMU rate < 45 Hz or gap > 0.1 s | 0 | 0 |
| Odometry gap > 0.1 s | 0 | 0 |
| No power sample | 0 | 0 |
| Robot stopped (v < 0.15 m/s) | 102 | 1 |
| Acceleration > 1 m/s² | 80 | 10 |
| Joystick released or reversed | 94 | 1 |
| Speed varied (cv > 0.25) | 114 | 6 |
| Turning > 30°/s | 110 | 22 |
| Mz spike (more than 2× its neighbours) | 39 | 14 |

- **The sensor data is complete** in every window.
- Every spike was inspected. Spikes are either real terrain events (the curb ramp at 21:29:08 with Mz 1.5, bumps) or
  driving artefacts: a stop and restart (21:32:21, 21:39:42 with pitch 26.9°) or a sudden speed-up to 1.12 m/s
  (22:04:17).
- **Rule:** a reading taken while the robot stopped, accelerated sharply or had the joystick released is excluded,
  because it measures the driving, not the ground. Turning is kept and flagged.
- Files: `readings_{s3r1,s3r2}.csv`.

## 3. Every patch, by eye
I reviewed all 982 canonical patches of the combined dataset on 13 contact sheets (`sheets/`), each tile labelled with
its surface and Mz.
- **No robot, no person, no patch in the wrong place.**
- **Surface labels from time windows are wrong at boundaries (±5 s):** 23 patches show a mixed or different surface.
  They are set to `transition`, never relabelled to another surface (`visual_review.json`).
- **Motion blur:** some patches are blurred (for example 901–909). Sharpness depends on the surface: concrete is
  smooth, so its median Laplacian variance is 131 against 930 for grass. The rule is therefore relative: a view
  with sharpness < 0.4 × its surface's median is blurred. The sharpest remaining view becomes the canonical image
  (`view_sharpness.json`).

## 4. Reading vs patch
- **The order of surfaces fits the physics.** Median Mz:

| Surface | Median Mz |
|---|---|
| asphalt | 0.38 |
| concrete | 0.43 |
| grass | 0.53 |
| packed gravel | 0.68 |
| loose gravel | 0.77 |

- **Within a surface, the variation is mostly not visible from above.** Asphalt patches that look identical range
  from 0.16 to 0.61, and cracks do not read higher. This is why the models only match surface type: the remaining
  variance has no visual cue at 1.5 m and ~1.3 cm/px.
- **Confounds** (Spearman within a surface, after the exclusions):
  - Speed: |ρ| ≤ 0.27. Everything was driven at a single speed.
  - Mω vs maximum pitch: +0.50 on grass, −0.55 on packed gravel. Bumps tilt the robot, so this is probably real ground
    shape.

## 5. Result: the v3 dataset
`datasets/20261010_jackal_s3_drone_v3/` contains **952 verified patches in 28 blocks of 20 m**. Excluded:
- 26 patches with driving artefacts;
- 54 patches that failed the robot check;
- 68 patches whose every view was blurred;
- people-screen v2 exclusions, as before.

Lists with reasons: `exclude_patches_v3.json`, `surface_override_v3.json`. Preregistration: `PROTOCOL.md` Addendum B and
Amendment B1 in `results/20261008_jackal_s3_drone_patches/`.

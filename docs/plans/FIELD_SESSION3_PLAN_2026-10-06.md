# Field session 3 — real Jackal + drone plan (prepared 2026-10-06)

**Goal:** collect in ONE outing the real data that the remaining paper and Step 7 items need. A human operates the
Jackal and the drone throughout; nothing here commands the robot. Base checklist (setup, topics, clocks, TF, offline
rules): `results/20261006_sprint/FIELD_NEXT_SESSION.md` — do all of it; this plan adds what it does not cover.

## What each part unlocks
| Part | Unlocks |
|---|---|
| A. Drone video over every lane, cones every 5 m, sync events | Real drone patches → real Table I (drone vs front camera); true ground speed (ΔV, slip) from the cone track |
| B. Two surfaces at two sites each, interleaved (gravel + grass; asphalt reference) | A surface result not confounded with site/day |
| C. Three speeds per lane | Speed as an input of the trajectory model; speed loss vs speed |
| D. Idle minute + battery V·I on every run | Real energy E (the paper's Mp) — the item simulation could not give |
| E. Slope pass up and down | Energy vs slope (separated from surface, as session 2) |
| F. Obstacle pass at a measured safe distance | Real d_min label for the risk output |
| G. Human-driven "straight vs planned" pair | Real version of the planned-drive test (Fig. 5) |
| H. Robot geometry | Static tip angle → tip-over risk as a fraction, not just max tilt |

## Kit (in addition to the base checklist)
- 20+ cones or flat markers, tape measure (30 m), 1 m reference bar for the drone image; printed lane sketch.
- Drone with spare batteries (≥ 4 flights × ~20 min), ND filter if sunny; camera set to nadir (gimbal −90°).
- D435 mount tilted down so the ground fills ≥ 70 % of the image (sessions 1–2 were ≈ half sky); measure the new pitch.
- Scale or spec sheet for mass; plumb line for centre-of-mass height (or the Clearpath spec), calipers for track width.
- Charged PS4 controller + USB cable; field laptop with ≥ 200 GB free; mirrored backup drive.

## Site layout
- Pick **two gravel and two grass lanes** (two sites per surface, ≥ 50 m apart) plus the **asphalt reference lane**.
  Each lane 25 m straight, cones every 5 m on both sides (lane width ≈ 2 m). Measure and photograph each lane.
- One lane with a gentle slope (3–6°) for part E; one lane with a solid obstacle (tree, post or parked box) beside it.
- Before driving, fly once over each lane at 15–20 m and confirm all cones and the robot fit in frame with margin.

## Run schedule (≈ 3 h on site; every run: drone video running, sync event = robot stop/go in view)
| Block | Runs | Detail |
|---|---|---|
| 0 Setup checks | — | Base checklist preflight; 30 s test bag; confirm dynamic TF recorded; clocks noted |
| 1 Idle | 2 × 60 s | Motors on, parked: start and end of the day (idle power, IMU reference) |
| 2 Surfaces × speeds | 5 lanes × 3 speeds × 2 directions = 30 passes | Speeds: slow (~0.3 m/s), baseline (0.54 m/s joystick mode used before), fast (~0.9 m/s if safe). **Interleave**: rotate lane order each round so no surface is driven all at once |
| 3 Slope | 3 × up + 3 × down | Baseline speed |
| 4 Obstacle | 3 passes at a measured lateral distance (e.g. 1.5 m), 3 at 3 m | Tape-measure the distance to the obstacle edge; never closer than the local safety rule |
| 5 Planned vs straight | 3 pairs | Mark two routes from start to goal across a mixed patch: straight through the rough ground and a detour on smooth ground (cones). Operator drives each, alternating |
| 6 Geometry | — | Measure track width, wheelbase, CoM height (or spec), sensor heights; photograph |

Record for every pass: lane ID, surface, direction, speed mode, start/stop UTC, drone file, notes (stall, slip, turn,
abort). Stop if the robot stalls or the ground is unsafe; a stalled pass is data, keep it.

## Before leaving the site
- Message counts and rates per topic; dynamic TF present; no gaps > 0.5 s in IMU; battery V and I both recorded.
- Drone videos cover every pass with the sync event visible; cones visible in every video.
- Checksums of bags and videos; two copies.

## After the session (offline, desktop)
1. Labels with the shared code (`scripts/field/build_trajectory_labels.py`): Mz (1–20 Hz), Mω, motor and battery
   energy minus idle, per 1.5 m patch and 2.5 m segment; flagged events kept.
2. Drone pipeline: cone track → robot ground speed; register drone frames to the lane (reprojection error reported);
   cut drone and front-camera patches; reject misregistered patches by a rule fixed before looking at results.
3. Real Table I: ResNet18 / DINOv2 / DINOv3, hold out whole sites (protocol S); constant and surface baselines.
4. Real energy model (J/m by surface, speed, slope) and the trajectory-model test on held-out sites.
5. Planned-vs-straight comparison: measured vibration and energy per route.

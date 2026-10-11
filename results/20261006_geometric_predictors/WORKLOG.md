# Work log — geometric predictors of the trajectory-outcome model (2026-10-06)

Plan: `docs/plans/TRAJECTORY_OUTCOME_PLAN_2026-10-01.md`, Step 4 "Geometric" (d_min from the drone obstacle map;
discovered area by ray-casting on the drone height map) + slope per segment for the tip-over input. Offline only: no
simulator, no GPU, no learning. Repository HEAD at start: `8281f2f`. Interpreter: `.venv-terrain/bin/python`
(numpy 1.21.5).

## Step 0 — Read the plan and the inputs
- `docs/field/PAPER_INPUTS_OUTPUTS.md` is NOT in the `main` working tree; it exists in git history (commit `c562d85`,
  field branch). Read from there (`git show c562d85:docs/field/PAPER_INPUTS_OUTPUTS.md`). Definitions used:
  A = 0.5 m ground cells first seen by the LiDAR within range R; d_min = closest LiDAR return above the ground.
- Held-out track survey: `results/20260926_test_track_heldout/frames/heldout_N{19,29,39}_E{5,8,11}_20m` (9 frames,
  each `.json` + `.depth.npy`). Depth is 144 × 256 px DepthPlanar, horizontal FOV 90° (verified earlier in
  `results/20260930_costmap_drive_test/depth_alignment_check.png`, used by `scripts/plan_drive_paths.py`).
  The Husky is parked inside the surveyed area in these frames (`husky_ned` in each `.json`): must be masked.
- Drive plans: `results/20261006_planner_models/plan_{resnet18,dinov3}_s0_inflate2p5/drive_plan.json`,
  `results/20260930_costmap_drive_test/plan_dinov2_s0_inflate2p5/drive_plan.json` (paths straight / planned / shortest,
  waypoints E,N every 1 m). None of the planner drives logged LiDAR (no `--lidar-hz` in `drive_models.sh`).
- Measured LiDAR exists only on the **seed-0 (training) track**, not on the held-out track:
  `experiments/20261001_*_s2_*` (T1–T4, `results/20261001_step2_brake_logging/`), `experiments/20261001_*_s3_*`
  and `experiments/20261002_*_s3_cal0*` (`results/20261001_step3_outcome_drives/`). All use
  `layout_seed 0`; the step-2 layout file's objects are identical to `results/20260926_test_track/layout_objects.json`
  (checked: only timestamps/paths/IMU-rate fields differ). The seed-0 drone survey with depth exists:
  `results/20260926_test_track/frames/v3_N{19,29,39}_E{5,8}_20m` (6 frames; E11 frames excluded there because the drone
  did not move). → Validation is possible on the seed-0 track, using its own survey.
- LiDAR facts (measured here on T1, scan 50): 16 channels at −10° … +10° (step 1.33°), 511 azimuth samples per channel
  per scan (≈ 0.70°), full 360°, sim range 50 m; sensor ≈ 0.37 m above the ground in front of the robot (median sensor-
  frame z of points 2–4 m away); scans every 0.19 s. Settings in `airsim_settings.json`: 16 ch, Range 50, 50 000 pts/s,
  10 rot/s (vertical FOV not set → plugin default, measured ±10°). This is NOT a VLP-16 (±15°, 2° steps); the model is
  parameterised so both can be run.

## Step 1 — Module `ml/trajectory/geometry.py`
- Height map from the survey depth (`survey_height_map`): absolute surface height per 0.25 m cell = −(drone NED D +
  planar depth), median over all pixels of all frames; obstacle cells = `ml.costmap.costmap.obstacle_cells` per frame
  (default here: > 0.5 m above the local ground, the LiDAR label's threshold) combined with `combine_frames`; the parked
  Husky (each frame's `husky_ned`) masked with 1.2 m radius.
- LiDAR ray-cast (`cast_scan`): 16 × 512 beams, 0.1 m march over the surface, first step at or below the surface is the
  return; beams that reach a no-data cell first are "unknown" (not counted).
- Labels (`scan_labels`): a re-implementation of `results/20261001_step2_brake_logging/lidar_check.py` used for BOTH the
  measured and the simulated returns, so prediction and measurement share one definition.
- **Regression check:** `measured_drive_labels` on T1 and T4 reproduces `lidar_check.json` exactly: T1 d_min 3.50 m,
  area 1264.5 m² (115 scans); T4 3.04 m, 1263.75 m² (121 scans).

## Step 2 — Height-map accuracy, and one bug found on T1 (development drive)
- Seed-0 survey map: 6 frames, grid 179 × 184 at 0.25 m (E −16.75…29.25, N 6.75…51.5), 98 % of cells known.
- **Check against the collision-probe ground** (`results/20260926_test_track/ground_grid_collision.npz`, line traces,
  N 13.5–44.5 × E 0.5–15.5): depth surface − probe ground: median +0.058 m (p05 +0.018, p95 +0.105). The absolute
  depth surface is accurate to ≈ 5–10 cm on the track.
- **Found (T1, first trial):** predicted area 977 m² vs measured 1142 m² (in the known region), and almost no
  predicted returns ahead of the robot at the start. Cause: the first ground layer was surface − (height above local
  ground from `depth_heights`), and that opening filter leaves up to **0.25 m false height on the slope near image
  edges** (E 8: ground −0.77 vs surface −0.52 vs probe −0.56 at N 13.5). The sensor was placed 0.25 m too low, almost
  level with the uphill ground ahead. Fix: ground = surface where the cell is not raised (< 0.3 m), filled under
  objects from neighbouring ground cells. After the fix, ground matches the probe like the surface does.
- T1 after the fix (same poses as the measurement, every 2nd scan): area 1143 m² predicted vs 1142 m² measured
  (Jaccard 0.85 of the cell sets); d_min (simulated returns, same label) 3.70 m vs 3.50 m measured; map clearance (no
  occlusion, distance to the nearest obstacle cell centre) 2.96 m. Attitude from the drone ground plane ('ground');
  with the logged quaternion: 1139 m², 3.59 m; with yaw only ('flat'): 1041 m².
- **T1 was used to find this bug, so T1 is a development drive, not a validation drive.** No other parameter was
  tuned on it (LiDAR geometry from the data in Step 0, label definitions from lidar_check.py).

## Step 3 — Validation design, fixed BEFORE running the other drives
- Drives (all seed-0 track, LiDAR 10 Hz): T2 `s2_brake02`, T3 `s2_brake03`, T4 `s2_brake04` (E 7 south), F1 `s3_f01`,
  F2 `s3_f02` (E 8 south), F3 `s3_f03` (curved path), t04 `s3_t04` (E 6 south; its capture gate FAILED,
  reported separately), cal01, cal02 (E 8 south). `s3_t05` has no route/metadata (failed capture) → excluded.
  T1 reported as development.
- Predictor configuration (frozen): `SIM_HUSKY_LIDAR` (16 ch, ±10°, 512 az, 0.37 m above the drone ground, area range
  15 m, obstacle range 20 m, self radius 0.8 m), attitude from the drone ground plane, poses = the measured drive's
  scan poses (every 2nd scan, nearest pose in time) so only the geometry model is tested, not path following. Area
  counted only on 0.5 m cells whose centre is on the known height map, for both predicted and measured.
- Provisional tolerance (my proposal, not the user's decision; plan Step 5 says the tolerance is fixed before the test):
  per drive |area error| ≤ 10 % and |d_min error| ≤ 0.5 m. Also reported: per-2.5 m-segment new-area and d_min errors,
  and the map-clearance d_min (no ray-cast) against the measured d_min.

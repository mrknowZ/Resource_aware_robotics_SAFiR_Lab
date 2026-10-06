# Step 6 — driven test of the multi-objective planner's trade-off (pre-registration, 2026-10-06, before any drive)

Plan: `docs/plans/TRAJECTORY_OUTCOME_PLAN_2026-10-01.md` Step 6 ("weights are the user's choice; alternatively show the
trade-off curve"). SIMULATION ONLY (HERCULES, simulated Husky). This tests the trade-off curve, so no single weight
choice is needed. Nothing below may change after the first drive; changes go to a dated amendments section.

## Paths (fixed; not re-planned)
Four ResNet18 candidates of the existing offline sweep `results/20261006_multiobjective_planner/sweep_raycast/sweep.json`
(held-out layout seed 1, seed-0 ResNet18 cost map, Dijkstra on 0.25 m cells, w_T = 0.1, energy weight 0, ray-cast area).
Waypoints: `drive_paths.json` (`make_paths.py`). Predicted by the planner:

| Name | Sweep tag | Length | Predicted ∫Mz | Map clearance d_min | Role |
|---|---|---|---|---|---|
| fast | w0 | 33.5 m | 20.58 | 3.0 m | shortest (straight through the strips) |
| balanced | w10 | 38.5 m | 13.96 | 3.0 m | intermediate point of the front |
| vibration_safe | w22 | 40.8 m | 13.09 | 2.5 m | low vibration, clearance ≥ 2.5 m |
| vibration_close | w20 | 42.4 m | 11.83 | 1.03 m | lowest predicted vibration, passes ≈ 1 m from a tree |

## Drives
- Held-out layout as built for the 2026-10-06 trajectory test (identical to `results/20260926_test_track_heldout`,
  checked at 19:20:59 UTC; nothing rebuilt since). Layout dir for the region labels: `results/20260930_costmap_drive_test/track_rebuild2` (identical record).
- 3 rounds × 4 paths = 12 drives; order rotated each round (round 1: fast, balanced, vibration_safe, vibration_close;
  round 2 starts with balanced; round 3 with vibration_safe). Speed control at 0.9 m/s (`--brake-kp 0 --min-throttle
  0.02`, as the trajectory capture set); pure pursuit look-ahead 1.5 m, steering gain 3.0; LiDAR 10 Hz; stuck after 5 s.
- Placement by tt_capture_run at the path start and initial heading. One retry only if nothing was driven.
- GPU_HOLD present; drone follower stopped during the set and restarted after.

## Measured outcomes (offline, after all drives)
Time T (motion start → stop); measured ∫Mz along the drive (`scripts/analyze_drive_test.py`, 3 m windows, 1–15 Hz,
first/last window excluded, as all earlier planner drives); d_min (LiDAR, `scripts/trajectory_outcomes.py`); discovered
area inside the survey region and all cells (`geometric_predictors.py validate`, every scan); max tilt; collisions; stuck.

## Hypotheses and pass rules (descriptive test, 3 drives per path; no CI claimed)
- **H1 time:** the order of mean T is fast < balanced < vibration_safe < vibration_close, and every fast drive is
  quicker than every vibration_safe and vibration_close drive.
- **H2 vibration:** in each of the 3 rounds, measured ∫Mz of balanced < fast, and both vibration_safe and
  vibration_close < balanced.
- **H3 clearance:** mean measured LiDAR d_min of vibration_close is at least 0.5 m below that of vibration_safe.
- **H4 trade-off:** report measured (mean T, mean ∫Mz, mean d_min) per path and which paths are dominated (worse or
  equal on all three). The planner predicts none of the four is dominated. Reported, no pass rule.
- **Secondary:** predicted ∫Mz / length / d_min (planner) vs measured, per path; and the trajectory-outcome model
  (`scripts/trajectory_test.py run`, unchanged training set) predicting T, mean Mz, Momega, ΔV, tilt for these 12
  drives against the same baselines as the trajectory test. Reported, not a pass/fail gate (layout already used).
- A failed hypothesis is reported as failed. A collision, stuck drive or gate failure is kept and reported.

## Amendments
- **A1 (2026-10-06 ≈ 23:00 UTC, before any drive).** The simulator had been closed after the trajectory test, so the
  held-out layout no longer exists in the scene. It is rebuilt (seed 1, order coarse_rock,fine_gravel,smooth, ground
  cache of the record) with the Husky parked at (9, 9), and the drives start only if the rebuilt object list is
  identical to `results/20260926_test_track_heldout/layout_objects.json` (same check as the trajectory capture set).
  The region labels then use the rebuilt layout folder. Nothing else changes.
- **A2 (2026-10-06 ≈ 23:30 UTC, after run 1, before run 2).** Run 1 (look-ahead 1.5 m) did not follow the planned
  paths (errors up to 3.7 m, vibration_close stalled ×3 off-path); its pre-registered verdicts stand and are reported
  in RESULTS.md. Run 2 repeats the identical design (same paths, order, rounds, hypotheses, analysis) with the
  controller of all earlier planner drives on this layout: look-ahead 3.0 m, steering gain 3.0. Run 2 is scored with the
  same H1–H4 and reported separately; neither run replaces the other.

# Trajectory-outcome test — pre-registration (written 2026-10-06 ≈ 19:10 UTC, BEFORE the capture set runs)

Plan: `docs/plans/TRAJECTORY_OUTCOME_PLAN_2026-10-01.md` Steps 4–5; next gate in `docs/HANDOFF.md` (2026-10-06 18:43).
SIMULATION ONLY (HERCULES, simulated Husky). Nothing here may be edited after the first test capture exists; changes go
below as dated amendments with reasons.

## 1. Data split (grouped by layout, never by window)
- **Test (primary):** the 10 held-out-layout drives of `capture_set.sh` block H (seed 1 layout, `to_H_*`): straight
  0.9 / 0.7 / 0.5 / fixed 0.15, S-curves, obstacle passes 1.5 / 2.5 m. Captured fresh; no label of them seen before scoring.
- **Test (secondary, reported separately):** the 8 existing seed-1 planner drives (`pm_*`, 2026-10-06) — already
  inspected by an earlier session, so not used for the pass/fail verdict.
- **Training:** block T (13 drives, seed 0 training layout), block S (7 slope drives, bare), and the existing Track D
  (seed 3) and bare-ground drives in `results/20261006_trajectory_captures_prep/labels_existing/`. **No seed-1 drive
  enters training.** Image-based heads train only on layouts with survey frames (seed 0, Track D); slopes and bare
  ground train the image-free heads.

## 2. What is predicted BEFORE a drive (inputs available pre-drive only)
Per 2.5 m segment along the **reference path** (lane line or waypoint polyline, not the driven track):
- reference: v_ref_reach = min(v_ref, 0.85 m/s governor), kappa_ref (reference curvature), fixed-throttle flag;
- image: the drone cost-map predicted Mz along the segment (mean and max over a 1.0 m wide corridor), from the
  layout's own 20 m survey frames and the patch model trained on the Region A seed-0 runs
  (`results/20260926_positive_control_eval/T_transfer_seed0_to_heldout/fold_0_seed0_to_heldout/dinov2_s0_tr/best.pt`,
  as used for all earlier held-out cost maps);
- geometry: predicted d_min and new area from `scripts/geometric_predictors.py` on the layout's survey frames.

Learned heads (ridge regression, α chosen by 5-fold CV grouped by drive inside training only): one per output —
segment Mz, Momega, speed ratio r = v_real / v_ref_reach, tilt_max. Features: [cost-map Mz mean, max, v_ref_reach,
kappa_ref, fixed-throttle flag]. **Image-free baseline heads:** same ridge with [v_ref_reach, kappa_ref, fixed flag] only.

## 3. Drive-level outputs, measurements, baselines
| Output | Predicted (pre-drive) | Measured | Baselines |
|---|---|---|---|
| Time T | Σ L_seg / (r̂ · v_ref_reach) | motion start → stop (trajectory_outcomes) | nominal L / v_ref_reach; speed-only head |
| Mean Mz | length-weighted mean of segment Mz | same over driven windows | constant (training mean); speed-only head |
| Mean Momega | as Mz | as Mz | constant; speed-only head |
| Mean speed loss ΔV | v_ref_reach · (1 − r̂) mean | v_ref_reach − v_real | constant; speed-only head |
| Max tilt | max of segment tilt_max | max over windows | constant; speed-only head |
| Discovered area A | geometric, along the reference path | LiDAR new cells (0.5 m, 15 m) summed | — (tolerance) |
| Closest obstacle d_min | geometric minimum along the path | LiDAR minimum over the drive | — (tolerance) |
Energy is NOT tested (the substep energy signals failed validation; `results/20261006_sprint/ENERGY_VERDICT.md`).

## 4. Pass criteria (fixed now)
- **Learned outputs (T, mean Mz, mean Momega, ΔV, max tilt):** PASS if the drive-level mean absolute error of the
  image head minus that of EACH of its baselines has a 95 % cluster-bootstrap CI (by drive, 5000 resamples) entirely
  below 0 on the primary test drives. Report also segment-level RMSE (bootstrap by drive). With ~10 test drives the
  test is weak: a non-pass is reported as "not shown", not as "no effect".
- **Geometric outputs:** PASS if |area error| ≤ 10 % AND |d_min error| ≤ 0.75 m on ≥ 80 % of the primary test drives
  (drives without a LiDAR return within 20 m count as d_min "not testable", reported, excluded from that fraction).
  Tolerances set from the seed-0 measured-pose diagnostic (area errors < 3 %, d_min errors 0.2–1.0 m), not from test data.
- Stuck / slow / turning windows are kept and flagged; a stuck drive's T is measured to its last pose and counts.
- Gate failures in check.json are reported; such drives stay in the test unless nothing was driven.

## 5. What would invalidate the run
A drive driven on the wrong layout (rebuild not identical to its record), LiDAR missing from a test drive, or a
training/test leak (any seed-1 window in training). Each is checked and logged in `WORKLOG.md` before scoring.

## Amendments
- **A1 (2026-10-06 ≈ 20:05 UTC, after labelling, BEFORE any image-head test error was computed or seen).** Missing
  cost-map value: one reference segment (to_H_lane_01, last 1.0 m, E 6 N 43.5–44.5) lies outside the held-out survey
  coverage, so the image head returned NaN and the drive-level image MAE was undefined. Rule: a segment without a
  cost-map value takes the image-free head's prediction (the image head has no image input there). Sensitivity: the
  scores are also reported with that drive excluded. Nothing else changes.

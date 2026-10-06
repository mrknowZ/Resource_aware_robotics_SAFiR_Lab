# Stall analysis — work log (2026-10-06). SIMULATION ONLY (HERCULES, simulated Husky). Offline, no simulator, no GPU.

Task: can "segment ends in a stall" be predicted before driving from pre-drive features?
Inputs (read only): `results/20261006_trajectory_test/labels_new/`, `results/20261006_trajectory_captures_prep/labels_existing/`,
`results/20261006_trajectory_test/refs/refs.json`, the three DINOv2 cost maps named in `FINDINGS.md`, capture folders
`experiments/*/Husky1/control.txt` and `route.json`. Reuses `ref_segments` / `CostMap` from `scripts/trajectory_test.py`
(imported, not modified). Interpreter: `/home/holetown/ros2_env/bin/python3` (numpy only; no sklearn in either env).

## Step 0 — inspection (before any fitting)
- Stall definition in the labels: drives.csv `stuck` = "no progress: < 0.1 m in 5 s (3 s in older drives) at throttle 0.85",
  `completed=False`; the last driven window gets `phase='stall'`. A stall ends the drive (absorbing).
- New drives: 7 stalls of 30 — but only **4 on the strip tracks** (to_T_lane_05, to_H_lane_03, to_H_lane_04,
  to_H_curve_03); **3 are on bare slopes** (to_S_C4_03, to_S_C4_04, to_S_C1_05). The task brief's "7 of 30 on rough strips"
  is therefore not accurate.
- Older drives: 4 `phase='stall'` (pv_slope_C4_down_01/02, pv_tD_fx6_02, pv_tD_pi_03) plus 5 fixed-throttle-0.15 slope drives
  (pv_slope_C1_up_04..06, pv_slope_C4_up_07/08) that stopped and timed out at ≈ 57 s without the stuck detector firing
  (their last window is `phase='tail'`, v ≈ 0.01–0.03 m/s for 45–54 s). They are physical stalls at the same places as
  the new slope stalls; counted as stalls (flagged "timeout").
- Track D (17 drives, same layout, same lanes): 2 stalls. pv_tD_pi_03 stalled on lane E −290 northbound where 3 other
  drives on the same lane/direction (fxP_03, fx3_03, fx6_03) crossed the coarse rock; pv_tD_fx6_02 stalled on lane −288
  southbound where fxP_02, fx3_02, pi_02 crossed. So identical pre-drive conditions give different outcomes there.

## Hypotheses (written BEFORE fitting anything)
- H1 Track stalls happen only on rough strips (coarse_rock / fine_gravel or their boundary), i.e. where the cost map's
  predicted Mz is high; no track stall on smooth ground.
- H2 On the strip tracks stall risk is higher at reference speeds below the governor (0.5–0.7 m/s), because the PI
  speed controller coasts at near-zero throttle there (overspeed regime) and the Husky enters the strip without drive
  torque; prediction: low v_ref → more stalls per rough-strip crossing.
- H3 Slope stalls are location-specific (C1 ≈ 3.2 m, C4 ≈ 11.4 m along the path) and independent of speed/throttle; the
  current pre-drive features (no slope/DEM term, no cost map there) cannot predict them.
- H4 Curvature has no detectable effect (too few events to see one).
- H5 Classifier expectation: with ≤ 3 training events that have a cost map, a classifier on [cost-map Mz max, v_reach,
  fixed-throttle flag] will at best modestly beat the constant base rate on the held-out layout, and the difference will
  not be statistically distinguishable (3 test events). A pass on so few events would not establish predictability.

## Pre-specified evaluation (written BEFORE fitting)
- Unit: 2.5 m reference segment from `ref_segments` (pre-drive: reference path + own layout's cost map). Label 1 if the
  stall position s* (driven travel, route.json `travel_m` / labels) lies in [a, b); 0 if b ≤ s*; segments after s* are
  dropped (never driven). Completed drives: all segments 0.
- Training: drives with layout_seed ≠ 1 (training layout seed 0, Track D seed 3, slope/flat/turn drives without seed).
  Test: layout_seed 1 (10 to_H_* + 8 pm_*).
- Model M1 (primary): L2 logistic regression (fixed penalty λ = 1 on standardised features; no tuning — too few events)
  on [cm_max, v_reach, fixed-throttle flag], fit on training segments that have a cost map (track drives).
  M0: constant = training base rate on the same segments. M2 (secondary): stratified empirical rate,
  P = (stalls + 0.5)/(segments + 1) within cells {rough: cm_max ≥ 0.5} × {v_ref < 0.85}.
- Metrics: segment Brier and log-loss vs M0; drive-level P(stall) = 1 − Π(1 − p_i) over all reference segments of the
  drive, Brier vs observed; ranking of stalled vs completed test drives. Leave-one-drive-out CV on training first.
- Slopes: described only (no cost map, no slope feature pre-drive).

## Step 1 — stall events (`stall_analysis.py events` → `stall_events.csv`, 16 events)
"Speed before" is the mean speed 1–3 s before the onset (onset = the last time the 1 s mean speed was above 0.15 m/s).
Entry values are the speed and throttle where the Husky entered the strip. No collision was flagged near any stall
(`new_collision` = 0).
| drive | layout | v_ref / control | s (m) | where | speed before / entry | throttle entry → after |
|---|---|---|---|---|---|---|
| to_T_lane_05 | seed 0 | 0.7 PI | 5.84 | coarse rock 4.2 m in (1st rough) | entry 0.88, before 0.87 | 0.22 → 0.85 |
| to_H_lane_03 | seed 1 | 0.5 PI | 13.21 | fine gravel 1.7 m in (1st rough) | 0.68 / 0.30 | 0.02 → 0.85 |
| to_H_lane_04 | seed 1 | 0.7 PI | 22.16 | coarse rock 0.5 m in (after gravel) | 0.50 / 0.74 | 0.03 → 0.85 |
| to_H_curve_03 | seed 1 | 0.5 PI | 33.16 | coarse rock 7.6 m in (after gravel) | 0.64 / 0.51 | 0.02 → 0.85 |
| pv_tD_pi_03 | Track D | 0.85 PI | 3.89 | coarse rock 2.2 m in (1st) | 0.85 / 0.87 | 0.36 → 0.85 |
| pv_tD_fx6_02 | Track D | fixed 0.6 | 24.81 | coarse rock 3.2 m in (after gravel) | 0.86 / 0.80 | 0.6 fixed |
| to_S_C1_05 + pv_slope_C1_up_04/05/06 | slope C1 | 0.9 PI; fixed 0.15 ×3 | 3.16–3.30 | bare, grade ≈7.5°, pitch → 7–9° | 0.86–0.87 | 0.53→0.85; 0.15 |
| to_S_C4_03/04 + pv_slope_C4_up_07/08 | slope C4 | 0.9 / 0.5 PI; fixed 0.15 ×2 | 11.35–11.48 | bare, grade ≈3.7° | 0.47–0.88 | 0.08–0.61→0.85; 0.15 |
| pv_slope_C4_down_01/02 | slope C4 down | 0.6 PI | 3.45 | bare, grade −4.4° | 0.67 | ≈0 → 0.85 |
- New drives: 4 of 30 stalled on the strip tracks and 3 on slopes. The brief's "7 of 30 on rough strips" is not right.

## Step 2 — pattern (`stall_analysis.py crossings` → `crossings.csv`, 71 rough-strip crossings)
- **H3 (slopes) supported.** Stall rates: C1 up 4/4, C4 up 4/4, C4 down 2/2, C2 up 0/7, B up 0/2. Speed and controller made no difference. C2 is the steepest path
  (8.4° max grade, against C1 7.7° and C4 6.1°), so grade does not explain the stalls. The Husky stops abruptly from 0.86 m/s and the pitch jumps to 7–9°. That points to a local
  terrain feature (lip or step), but I did not identify it (no images inspected). These stalls cannot be predicted from the current features: the slopes are outside every cost map and there is no
  slope/DEM term.
- **H1 supported.** Every track stall was on a rough strip (5 coarse rock, 1 fine gravel); none was on smooth ground.
- **H2 supported, but not tested blind:**
  - PI, v_ref 0.5–0.7: 4 stalls in 10 rough crossings, 4 of 6 drives (95 % Wilson 0.30–0.90).
  - PI, v_ref 0.85–0.9: 1 in 29 crossings, 1 of 15 drives (0.01–0.30).
  - Fixed throttle: 1 in 32 crossings, 1 of 16 drives.
  - Fisher one-sided p = 0.011 (slow PI against fast PI). The split was chosen after seeing the held-out stalls.
- **Mechanism (inference).** At v_ref below the governor the PI controller overspeeds and coasts into the strip with the throttle at 0.02–0.22 (all 4 slow
  stalls; at v_ref 0.9 the entry throttle was 0.37–0.85). Once stopped on rock, 0.85 throttle does not restart the Husky. Coasting in is not sufficient
  on its own: to_T_lane_04 and to_T_curve_04 (v_ref 0.5, entry throttle ≈ 0.02–0.04) crossed the coarse rock.
- **Not "the first strip".** 3 strip stalls were on the first rough strip and 3 on a later one. **H4:** lanes and curves both stalled, so curvature showed no visible effect.
- **Random part.** On Track D the same lane, direction and surface gave different outcomes (pi_03 stalled where fxP_03, fx3_03 and fx6_03 crossed;
  fx6_02 stalled where fxP_02, fx3_02 and pi_02 crossed). Even a perfect pre-drive model can only give a probability there.

## Step 3 — classifier (`stall_analysis.py classify` → `classify.json`, `segment_predictions.csv`)
Training: 367 segments with a cost map from 30 training-layout drives, **3 events**. Test (seed 1: 10 to_H + 8 pm): 243 segments, 18
drives, **3 events** (1 test segment had no cost map; at drive level it got the M0 rate).
| model | train LODO log-loss | test seg log-loss (Δ vs M0, 95 % CI by drive) | test drive Brier (Δ vs const, CI) |
|---|---|---|---|
| M0 constant 0.0082/seg (drive rate 0.10) | 0.0508 | 0.0674 | 0.143 |
| M1 logistic [cm_max, v_reach, fixed] | 0.0458 | 0.0614 (−0.019…+0.004) | 0.127 (−0.017, −0.039…+0.001) |
| M2 table rough(cm_max≥0.5)×slow(v_ref<0.85) | 0.0534 | 0.0487 (−0.047…+0.001) | 0.051 (−0.093, −0.212…+0.012) |
- M1 did not beat the constant. Its speed coefficient is about 0 (−0.02 standardised), because only 1 of its 3 training events was slow.
- M2 gave the 3 stalled test drives drive-level P = 0.57–0.62, and every completed drive ≤ 0.49. That ranking is perfect; chance would give it 1/816.
  - Its biggest false alarm is to_H_obst_02 (0.49), which comes from the prior on a 9-segment cell.
  - Its segment probabilities are poorly calibrated: 0.068 on the stall segments.
  - Both CIs include 0, and the slow split was informed by the test stalls.
- **Verdict: not shown.** M2 is a hypothesis for a pre-registered test, not a result.
- **Not concludable:** that cost-map Mz adds anything beyond "is the route on a rough strip"; a calibrated stall probability; a speed
  threshold (only 0.5, 0.7, 0.85 and 0.9 were driven); anything about slopes.

## Step 4 — proposal (time term + extra drives)
- **Separate output.** Keep P(stall) as its own output, scored with Brier or log-loss against the constant. Score time only on completed drives: a stalled
  drive's T is "time to the stall + detector time".
- **Expected time.** Stalls are absorbing. With q_i = Π_{j<i}(1−p_i):
  E[T] = q_{n+1}·T_full + Σ_i q_i·p_i·(T_{<i} + τ), where τ is a mission-defined recovery penalty (τ = ∞ means avoid).
  A planner can also use the chance constraint 1 − q_{n+1} ≤ α. Until p_i is validated, use p_i from M2. Treat slope C1/C4 as a known-hazard map: that is location memory, not prediction.
- **Pre-registered drives (simulation).**
  - Before driving, commit M2 refitted on ALL current data.
  - Use a fresh, never-used layout seed with straight lanes across all three strips. v_ref ∈ {0.5, 0.6, 0.7, 0.8, 0.9} × 6 = 30 drives, lateral offsets
    randomised. Pass if drive Brier beats the constant with a by-drive CI below 0 and the slow-cell rate falls inside the stated interval.
    With 30 drives the slow-cell rate is known only to about ±0.2.
  - Mechanism arm (needs approval; it changes the controller): the slow drives with a throttle floor or feed-forward at strip entry.
  - Slopes: inspect the camera at C1 3.2 m and C4 11.4 m first, then 6 drives per site with ±1 m lateral offsets.

## Note
- The harness refused to write `FINDINGS.md` ("subagents return findings as text"). The findings are therefore in this WORKLOG (steps
  1–4) and in the report to the caller.
- A knowledge-base entry is still pending, because writes outside this folder were not allowed.

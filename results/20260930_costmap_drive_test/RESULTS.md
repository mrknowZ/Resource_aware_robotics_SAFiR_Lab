# Drive test of the cost-map path on the held-out track — 2026-10-01

**Question:** the cost map (`results/20260930_costmap_heldout/`) predicts that a detour around the track is smoother
than the straight line through it. Is that true when the robot actually drives both paths?

**Answer: yes, in simulation.** Over 3 drives each, the planned path gave **1.22 Mz × m** of measured vibration and the
straight path **24.07 Mz × m**: **95 % less**, for a 21 % longer drive (40.5 m vs 33.4 m). The detour ground, which no robot
had driven before, measured **Mz 0.037–0.044**: about 10× the smooth strip, but about 20× below the gravel. One of 4
straight attempts got stuck in the rock strip; none of the planned drives did. The map ranked the paths correctly but
over-predicts the smooth ground (detour dirt: predicted 0.32–0.34, measured ~0.04).

![drive test](drive_test.png)

## Setup
- **Simulator:** HERCULES UE 5.4 standalone, `RuralAustralia_Example_01` (`experiments/20260930_213342_sim_start/`).
- **Track:** the held-out track (seed 1: rock N 15–23, gravel N 25–33, smooth N 35–43) rebuilt with
  `build_test_track.py` into `track_rebuild2/`. All 2112 objects are **identical** to the recorded
  `results/20260926_test_track_heldout/layout_objects.json`.
- **Map and plan:** DINOv2 seed-0 cost map (trained on the other track only). Obstacles from the survey depth (taller
  than 1 m, or taller than 0.4 m with steep sides; 2.5 m safety margin) and the roadside fence zone are blocked
  (`plan_dinov2_s0_inflate2p5/`). Start (E 9, N 11.5), goal (E 9, N 45).
  - **Straight:** 33.5 m, 8 m of rock and 8 m of gravel. Predicted 20.9 Mz × m.
  - **Planned:** 41.6 m, 0 m of rock or gravel, at least 2.65 m from any obstacle. Predicted about 10 Mz × m.
- **Driving:** pure pursuit (`scripts/path_follow.py`), 0.9 m/s, steering gain 3.0, look-ahead 3 m, the same for both
  paths. The drone was at 20 m, as in training. Alternating order: straight, planned, straight, planned, … (`final.sh`, `final.log`).
- **Measurement:** `scripts/analyze_drive_test.py`. Mz in 3 m windows along the driven track (same method as
  `rae check`), first and last window excluded. The prediction is read from the map along the **driven** route.

## Results (final set, `analysis_final/DRIVES.md`, `drive_test_summary.json`)

| Drive | Capture | Driven (m) | Measured Mz × m | Predicted Mz × m | Mean Mz | Path error max / mean (m) | Gates |
|---|---|---|---|---|---|---|---|
| straight 1 | `experiments/20260930_233028_cmf_straight01_capture` | 33.2 | 24.55 | 18.57 | 0.909 | 0.23 / 0.04 | PASS |
| straight 5 | `experiments/20260930_233607_cmf_straight05_capture` | 33.4 | 24.16 | 18.87 | 0.895 | 0.24 / 0.07 | PASS |
| straight 7 | `experiments/20260930_233926_cmf_straight07_capture` | 33.7 | 23.51 | 19.75 | 0.871 | 0.35 / 0.09 | PASS |
| planned 2 | `experiments/20260930_233159_cmf_planned02_capture` | 40.6 | **1.33** | 10.08 | 0.040 | 0.90 / 0.30 | PASS |
| planned 4 | `experiments/20260930_233440_cmf_planned04_capture` | 40.4 | **1.13** | 10.44 | 0.034 | 0.85 / 0.31 | PASS |
| planned 6 | `experiments/20260930_233741_cmf_planned06_capture` | 40.4 | **1.22** | 10.44 | 0.037 | 0.84 / 0.30 | PASS |
| straight 3 | `experiments/20260930_233336_cmf_straight03_capture` | 8.5 | — | — | — | — | **FAIL: stuck in the rock strip** after 15 s |

Measured mean Mz per region (3 drives each; predicted in brackets):

| Region | Straight drives | Planned drives |
|---|---|---|
| coarse rock | 1.79–2.02 (1.28–1.35) | — |
| fine gravel | 0.69–0.99 (0.58–0.62) | — |
| smooth strip | 0.002–0.003 (0.15–0.17) | 0.006 (0.13) |
| outside the track (detour dirt) | — | **0.037–0.044** (0.32–0.34) |

- **Straight vs planned:** 24.07 vs 1.22 Mz × m on average. The 3 drives of each path agree to within ±2 % (straight) and
  ±9 % (planned), and the two ranges are far apart.
- **The detour is verified smooth.** It was the open question of `results/20260930_costmap_heldout/` (that ground had never
  been driven).
- **The map ranks correctly but is not calibrated:** it under-predicts the rock (1.3 vs 1.8–2.0) and over-predicts smooth
  ground (0.13–0.34 vs 0.002–0.04). So the map understates how much the detour gains (it predicted 46 % less, measured 95 %
  less).
- **Safety:** the planned drives stayed 1.75–1.81 m from the nearest obstacle (raw depth cells); the straight drives 2.99 m.

## Preliminary set (before tuning; `analysis_preliminary/`)
Steering gain 0.9 and look-ahead 2 m, plan with a 1.5 m margin:
- Straight drives 1/3/5: 20.4, 23.4 and 20.9 Mz × m, all PASS.
- Planned drive 2: 3.49 Mz × m, PASS, but up to 2.4 m off the line.
- Planned drives 4 and 6: **invalid**. Drive 4 wandered 82 m with a speed-gate fail; drive 6 got stuck on the fallen logs
  at E 19.6 / N 18.8, which the obstacle map does mark.

These failures led to the 2.5 m margin and the stronger steering (WORKLOG steps 14–16). The direction of the result is the
same.

## Problems found and fixed on the way (details: `WORKLOG.md`)
1. **Roadside fence:** the first start point was 0.6 m from the fence; moved 2.5 m north of it.
2. **No obstacle layer** in the cost map (as in the paper): added from the survey depth. Two rule versions failed on slopes
   and image edges before the tall/steep rule worked.
3. **Speed gate assumed straight drives:** fixed for path drives. Verified on the first path drive (0.901 vs 0.9 m/s).
4. **Drone would not take off on RA01:** `rae drone up` fails; `tt_probe.lift` (climb command, then teleport, then hover)
   works. Recorded in the knowledge base; `Rig.ensure_airborne` is not fixed yet.
5. **Placement failed at heading 90°:** the drone stalls 2.7 m short of its station point. Workaround: place at 0°, then
   `rae husky turn 90`.
6. **Loose path following:** steering gain 0.9 → 3.0 and look-ahead 2 → 3 m (tuning drives `cm_tune01/02`).

## Limits
- **Simulation only**, on props we placed, on one map. Nothing here is evidence about real terrain.
- One start/goal pair and one map (DINOv2 seed 0). 3 valid drives per path; no statistical test beyond the clear separation.
- **IMU rate:** the IMU updated 87–92 times/s in these drives, against about 60 in the training runs (it follows the render
  frame rate). Rock Mz here (1.8–2.0) is above the held-out median (1.29), possibly because of this. Straight and planned
  were driven in the same session, so their comparison is not affected.
- The detour is longer (+21 % driven). The cost function decides that trade-off (distance weight 0.1); energy is not measured.
- The captures (2.1 GB) are in `experiments/` and not in git.

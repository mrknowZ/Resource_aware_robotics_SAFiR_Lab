# Week 9 running record — 6 October to Tuesday 13 October 2026 (presentation day)

**Purpose:** the source for the Week-9 presentation and report. Updated as work happens (newest entries at the bottom of
each day). Starts where the Week-8 deck ended (`results/20261005_week08_presentation/`, v3 commit 33dafd6, 6 Oct ≈ 06:15
UTC). Every item names its evidence. Simulation results are not real-robot results. Times UTC.

## Headline results so far
| # | Result | Verdict | Evidence |
|---|---|---|---|
| 1 | Blur "helps" the drone model (opposite to paper Fig. 4) was a **data leak**: the paper's 5-fold split puts patches 0.3 m apart from the same drive in training; with drive-grouped folds the blur effect is −0.010 / +0.003 / +0.017 (no reliable effect) | Explained — Fig. 4 inversion withdrawn | commit 3c55194; `results/20261003_blur_investigation/WORKLOG.md`; KB `evaluation.md` |
| 2 | Simulated battery energy (Mp): per-substep wheel-energy signals fail the pre-registered physics tests (slope mass ratio 0.19 vs 1.0 required; acceleration ratios far off; T6/T7 fail); terrain ordering holds | **FAIL** — no validated simulated Mp; energy kept out of the planner | `results/20261006_sprint/ENERGY_VERDICT.md`, `results/20261003_power_model/` |
| 3 | Planner drives on ResNet18 and DINOv3 cost maps: paths cross only smooth ground, ≈ 95 % less vibration than straight drives, 18–20 % longer | Reproduced for 3 backbones | `results/20261006_planner_models/RESULTS.md` |
| 4 | Stabilised drone camera result recomputed independently on the strict new-location test: drone Mz error 0.403 / 0.417 / 0.407 vs front 0.549 / 0.543 / 0.528 (ResNet18 / DINOv2 / DINOv3) | Holds; protocol P alone is not generalisation evidence | `results/20261006_sprint/RECOMPUTED_E5.json`, `DATASET_AUDIT.json` |
| 5 | Real Jackal field results re-run from the raw releases: key outputs byte-identical | Reproducible | `results/20261006_sprint/FIELD_REPRODUCTION.md` |
| 6 | Held-out-layout trajectory test (time, vibration, speed loss, tilt, area, clearance predicted before driving) | **Running** — pre-registered 6 Oct 18:51 | `results/20261006_trajectory_test/` |

## Day log

### Tuesday 6 October
- 06:22 Blur investigation closed: the blur gain was the protocol-P neighbour leak (commit 3c55194).
- 06:27–10:18 Simulated power validation (pre-registered T0–T7): logger had to move to its own process to meet the 20 Hz
  log gate (3a8cd5a); random "logger did not start" failures fixed (4144a3f); verdict: wheel-energy signal not validated
  (bf88127).
- 15:08 Research flow chart of the trajectory-outcome model, supervisor's inputs → outputs (a8525c2).
- 16:11 Planner drives: ResNet18 and DINOv3 maps avoid rough ground, ≈ −95 % vibration (aab7ea6).
- 16:17–18:43 Per-substep energy counters deployed and validated → FAIL (f423950, b089e17); sprint audit and evidence
  package (`results/20261006_sprint/`: FINAL_REPORT, COMPLETION_MATRIX, PRESENTATION, REPRODUCE); handoff (122c0a6).
- 18:45 Field results reproduced byte-for-byte from local raw releases (79ca05c).
- **18:51 Trajectory test pre-registered** (824ac22): test = 10 new held-out-layout drives (no held-out drive in
  training); pre-drive predictions from the planned path + drone cost map; ridge heads must beat nominal-time,
  constant and speed-only baselines (drive bootstrap); geometry tolerances: area ±10 %, closest obstacle ±0.75 m on
  ≥ 80 % of drives. Energy excluded (failed validation). The step-3 outcome-label columns (left uncommitted by the
  earlier session; 40 tests pass) committed with it.
- 18:51 30-drive capture set started (slopes 7, training layout 13, held-out layout 10; LiDAR on).
  Scoring script `scripts/trajectory_test.py` written; reference-path extraction checked on the 53 existing drives.

## Problems and solutions (this week)
| Problem | Cause | Solution | Evidence |
|---|---|---|---|
| Blur appeared to help (paper says it hurts) | 5-fold by patch leaks same-drive neighbours into training | Drive-grouped folds; effect vanishes | 3c55194 |
| Power-validation captures failed the 20 Hz log gate | Wheel-energy logger shared the capture loop | Logger in its own process | 3a8cd5a |
| Random "logger did not start" capture failures | Start-up race in the capture loggers | Fixed start handshake | 4144a3f |
| Validation render-wait deadlock (frame-rate test T7) | Wait loop never released | Fixed | 9c967e3 |
| Simulated energy not physical (slope mass ratio 0.19) | Chaos wheel torque/energy model (open: torque scale, governor pulses) | Not fixed — energy weight kept at zero | ENERGY_VERDICT.md |
| Test-plan time written wrongly (≈19:10 vs 18:51:33) | Typed estimate | Commit time is authoritative; correction logged, plan body unchanged | trajectory_test WORKLOG |

## Open items (for the "what is left" slide)
- Finish and score the trajectory test (labels, training-layout cost map, geometric predictor, scores).
- Energy: root cause of the failed physics tests; physics fix; fresh full validation.
- Real Jackal field session 3: gravel + second sites interleaved, drone video with cones, three speeds, robot geometry.
- Multiobjective planner: same-session shortest / vibration / multiobjective drives.
- Original exploration phases (frontier, resource monitor, return reserve) not started.

## Figures and files for slides
- Week-8 deck (previous week): `results/20261005_week08_presentation/`
- Sprint package: `results/20261006_sprint/` (PRESENTATION.md, COMPLETION_MATRIX.md)
- Planner drives: `results/20261006_planner_models/`
- Trajectory model flow chart: `results/20261006_trajectory_model_figure/`

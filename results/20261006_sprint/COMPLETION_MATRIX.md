# SAFiR execution sprint — completion matrix (2026-10-06)

Evidence was inspected at `main` commit `2b96413`; the real Jackal label analysis is on `field/jackal-s1-s2-labels-20261004` at `33dafd6`. This matrix records the starting gate. A script or dataset existing is not a validation result. The original exploration phases remain separate from the approved terrain-awareness and trajectory-outcome workstreams.

| Requirement | Existing evidence | Missing implementation | Missing validation / acceptance criterion | Priority |
|---|---|---|---|---|
| Simulated Mz/Mω terrain prediction | `results/20261002_paper_completion/FINAL_REPORT.md`; strict location splits and driven field-E routes | No essential model component | Keep run/location grouping, constant and surface baselines; audit saved predictions and registration | High |
| Drone versus front camera | `results/20261003_gimbal_experiment/e1_S/table1/TABLE1.md`, 1,456 paired patches | Real paired aerial processing | Strict location-grouped comparison; Protocol P cannot establish generalization | High |
| Simulation electrical-energy analogue | `results/20261003_power_model/validation_results/RESULTS.md` rejects per-game-tick wheel signal; new substep counters logged | None until data verdict | Apply unchanged `VALIDATION_PLAN.md` T0–T7 gates to both new signals; shaft/traction work must not be called battery energy | **Gate 1** |
| Real Jackal labels | Field branch `results/20261004_jackal_s1_s2_labels/`: asphalt and grass Mz/Mω, energy estimates | Drone correspondence, calibrated camera geometry, reliable session-2 dynamic TF | Multisite interleaved surface test; present two-session comparison as exploratory | High |
| Trajectory outcomes | `scripts/trajectory_outcomes.py`; 53 drives/671 windows in `results/20261006_trajectory_captures_prep/` | Pre-drive learned evaluation and aggregation contract; energy only if gate passes | Held-out-layout drive-level tests against nominal-time, constant, speed-only, geometry and controller baselines as appropriate; bootstrap by drive | High |
| Coverage and clearance geometry | `scripts/geometric_predictors.py`, `results/20261006_geometric_predictors/` | Full proposed-path interface may need wiring | Compare pre-drive predictions on held-out drives to LiDAR measurements; measured-pose diagnostic is separate. Fix tolerances before test | High |
| Planner comparison | `results/20261006_planner_models/RESULTS.md` has matched straight and vibration-map drives | Multiobjective planner prototype exists untracked; integration incomplete | Hard constraints before cost; same-session shortest/vibration/multiobjective drives with independent repetitions and all outcomes logged | Medium |
| Original exploration phases | Historical ROS/Nav2 and terrain geometry prototypes; `docs/plans/PHASES.md` | Frontier, resource monitor, return reserve and degraded-mode integration | Original sequential phase PASS criteria unchanged; no whole-project completion claim | Medium |
| Reproducibility package | Saved scripts, manifests, logs, reports; `docs/PROJECT_BRIEFING.md` | Consolidated commands/environment/commit list and concise deck | Commands checked against current code; report all failed and incomplete runs | Medium |

## Current capture incident

The substep validation wrapper completed 29 bare-ground captures and 20 Track-D captures. Track-C log `validation/s3_trackC_ss.log` ends while launching run 6. Its manifest has five completed captures, not the planned six. The top-level `ss_all.log` has no Track-C completion line, no slope-B session and no final completion line. The wrapper is no longer running. Do not treat this as a completed validation run; inspect the partial run and score the available data without silently filling the missing drive.

## Status after this audit

| Requirement | Implementation | Validation now | Remaining acceptance gate |
|---|---|---|---|
| Strict-location synthetic Mz/Mω | ResNet18/DINOv2/DINOv3 saved models and predictions | Pooled RMSE independently recomputed; held-out test locations; within-run validation overlap recorded | Independent real multisite paired aerial test; no model-superiority claim |
| Fixed-goal vibration routes | Three model-map plans and saved drives | Planner masks/routes reproduced; one-layout same-session straight versus ResNet18/DINOv3 descriptive effect | More layouts and independent same-session repetitions for a general claim |
| Simulation Mp | Substep shaft/traction counters implemented | **FAIL** both against unchanged T0–T7 on 53 accepted captures; two planned parts missing | Root cause, physics fix, fresh full preregistered test |
| Trajectory labels | 53 drives / 671 windows; slow/stuck preserved; 40 targeted tests pass | Offline label construction checked; 0 LiDAR windows in the 53-drive table | Held-out-layout pre-drive learned heads and baseline comparisons by drive |
| Geometry | Survey ray caster and path API exist | Measured-pose seed-0 diagnostic: area close; clearance misses proposed tolerance on cal01 and gate-failed t04 | Freeze acceptance tolerance and test proposed-path predictions on held-out layouts |
| Multiobjective | Hard blocked cells, vibration/time and prototype clearance/area/tilt terms | Offline plan reproduction and predicted sweeps only | Same-session shortest/vibration/multiobjective driven comparison; validated layers only |
| Real Jackal | Shared branch pipeline, session-1 and session-2 tables | Raw-release rerun in detached worktree; key CSV/JSON outputs byte-identical; site/date confounded | Interleaved multisite passes, ground speed, TF/timing/calibration, aerial imagery |
| Original frontier/resource plan | No integrated frontier/resource/return-reserve implementation found | Original Phase 1 remains unpassed | Follow original ordered simulation/field acceptance; energy/resource calibration |

Detailed claims and evidence: [FINAL_REPORT.md](FINAL_REPORT.md). Reproduction commands: [REPRODUCE.md](REPRODUCE.md).

# SAFiR MASTER EXECUTION PLAN

Living execution record. Updated 2026-10-10 EDT (2026-10-11 UTC); baseline Git `7f69231` on `main`. Status is based on local evidence, not a claim that a green command or a model file proves research validity. **Do not put measured values in a template.** The milestone numbers below are this execution plan, not the historical `docs/plans/PHASES.md` phase gates. Earlier plans remain provenance; this file records current decisions and evidence.

Legend: ✅ validated · 🟡 partial · 🔴 blocked · ⬜ not started · ❌ failed. `BLOCKED_HUMAN` means a physical measurement or operator-run capture is needed. All output artifacts belong in `experiments/` (captures), `datasets/` (datasets), `results/` (evaluations), or `models/` (weights).

## 1. Research Goal

**Update 2026-10-21 (D-018):** title *Resource-Aware Off-Road Robotic Exploration Using Aerial Traversability
Priors*. The predictor's inputs and outputs are fixed:
- inputs: UAV aerial view; robot (fixed); sensors (fixed); trajectory reference (x, ẋ);
- outputs: time; energy use with remaining battery; discovered area; traversability (IMU vibration, Δv); risk (LiDAR
  d_min, gyro tip-over).

Canonical definition: `docs/field/PAPER_INPUTS_OUTPUTS.md`. The state of the exploration milestones R0–R7 is in
`docs/status/CURRENT_STATUS.md` (2026-10-21) and `docs/plans/PROJECT_PLAN.md`. The M1–M12 entries below are the
evidence record up to 2026-10-11; where they list outputs differently (for example Mz/Momega as traversability),
D-018 wins.

**Update 2026-10-13 (D-017):** the active goal is resource-aware off-road exploration
(`docs/plans/RESEARCH_SCOPE.md`, work packages R0–R7 in `docs/plans/PROJECT_PLAN.md`). The trajectory-outcome
predictor below is the per-frontier predictor inside the explorer. Milestones M1–M12 below remain the evidence
record for that predictor and its gates. Next single action: section 18.

For a fixed Jackal and sensor configuration, use an aerial view and a reference trajectory to predict segment and route outcomes: time, valid battery energy, observed area, vibration, speed loss and risk. Apply a hard safety gate before choosing a route, compare staged planners, then evaluate measured outcomes under human supervision. The immediate validated subproblem is real aerial/front imagery → 1–20 Hz log-band-power vibration; broader exploration is still deferred. Evidence: `docs/plans/RESEARCH_SCOPE.md`, `docs/field/PAPER_INPUTS_OUTPUTS.md` (2026-09-14/2026-10-04; current baseline `7f69231`). Next dependency: keep every outcome tied to its measurement and gate.

## 2. Original September Plan

September's active plan was sensor/capture readiness → aligned image/IMU patches → constant/ResNet18 → DINOv2/DINOv3 on the same splits → cost maps/offline routes → separately approved field test. Original Phase 1 was not formally passed, and Gazebo is frozen. D-013 permits parallel offline development. This is historical scope, not evidence that every phase passed. Evidence: `docs/plans/PROJECT_PLAN.md`, `docs/plans/PHASES.md`, `docs/plans/RESEARCH_SCOPE.md` (2026-09-14 onward; `7f69231`). Next dependency: preserve those gates while following the October 1 trajectory-outcome extension.

## 3. Professor Methodology

The supervisor's October 1 input is one fixed robot/sensor suite, a UAV observation and a reference trajectory `tau_ref={x_ref(t), v_ref(t)}`. Outputs are time T, battery energy E when validated, newly observed area A, Mz/Momega, true speed loss, clearance and tip-over risk. Work per approximately 2.5 m segment, aggregate consistently to the path. Real Jackal IMU is about 50 Hz: `Mz=ln(1+P_1–20Hz(a_z))`, not raw acceleration, power alone, or the paper's 1–30 Hz band. Evidence: `docs/field/PAPER_INPUTS_OUTPUTS.md`, `docs/plans/TRAJECTORY_OUTCOME_PLAN_2026-10-01.md`, `ml/terrain_costs/labels.py` (2026-10-01/04; `7f69231`). Next dependency: independent ground-speed and energy validity before using those outcomes as labels.

## 4. Current Verified State

| Item | State; evidence; date/commit; result and interpretation; next dependency |
|---|---|
| Real data | 🟡 `experiments/20261007_jackal_outdoor_s3/SESSION_NOTES.md`, `results/20261009_s3_verification/VERIFICATION.md`; 2026-10-07/10, `7f69231`: two bags, about 1 km, five named surfaces and 952 verified drone patches at one speed/day. Surface and route remain confounded. Next: M2 independent-site protocol. |
| Real Mz | 🟡 `results/20261008_jackal_s3_drone_patches/v4_blocks_Mz/GATE_REPORT.md`; 2026-10-10, `7f69231`: ResNet18 RMSE 0.1895 vs constant 0.2421, but surface oracle 0.1832; no finer-than-surface claim. Next: independent site and M3. |
| Paired views | 🟡 `results/20261010_s3_front_camera/TABLE1.md`, `FUSION_SENSITIVITY.md`; 2026-10-10, `62d24d8`/`7f69231`: 885 paired patches, no reliable overall UAV Mz advantage; camera-mount sensitivity is robust over tested estimates, but no measured mount. Next: M1. |
| Fused image energy | 🟡 `results/20261010_s3_front_camera/FUSION_SENSITIVITY.md`, `results/20261010_s3_route_level/RESULTS.md`; 2026-10-10, `62d24d8`/`7f69231`: within-area fused energy beats a surface oracle, but R1→R2 does not confirm it; 14 route chunks give 5.5% MAPE. Next: independent field/energy tests. |
| Global registration | ❌ `results/20261010_s3_deployment/DEPLOYMENT_PACKAGE.md`, `docs/knowledge_base/data_pipeline.md`; 2026-10-10, `7f69231`: 6–26 m disagreements preclude narrow-corridor WGS84 navigation. Next: M5 local maps and registration protocol. |
| Camera software | ✅ readiness / 🔴 measurement: `results/20261011_camera_calibration_check/estimated_vs_control/calibration_check.json`, `scripts/field/front_camera_model.py`; 2026-10-10 EDT, uncommitted over `7f69231`: the pre-existing knowledge-base entry reports a 9,176-patch byte-identical recut (not rerun here); saved 94-pair error is 9.1 px estimated vs 11.8 px deliberately wrong. This session checked six-value loading, empty-template rejection, legacy projection parity and nonzero lateral/yaw effect. This does not measure the mount. Next: human measurement. |

## 5. Research Architecture

`UAV imagery + reference trajectory + fixed Jackal/sensors → valid segment geometry/terrain/outcome predictions → route aggregation → hard safety gate → staged planner → human-supervised Nav2/field execution → measured outcomes → future training labels`. Keep simulation Husky separate from real Jackal, and held-out field data out of training. Evidence: `docs/field/PAPER_INPUTS_OUTPUTS.md`, `docs/plans/TRAJECTORY_OUTCOME_PLAN_2026-10-01.md` (2026-10-01/04; `7f69231`). Next: implement only after each prerequisite is measured or honestly marked unavailable.

## 6. Milestone Dependency Graph

`M1 measured camera` → definitive paired-view rerun. `M2 independent terrain collection` → real generalization gate. `M3 LiDAR→Mz` → `M4 RGB+LiDAR`. `M5 registration` → globally usable aerial prior/real routes. `M6 energy validity` → energy branch of `M7 segment predictions` → `M8 aggregation`. Valid parts of M7/M8 and M5 → `M9 hard safety gate` → `M10 staged planner` → `M11 simulation ablation` → `M12 human-run Jackal validation`. Software preparation may run ahead; scientific PASS may not. Evidence: `docs/plans/PROJECT_PLAN.md`, `docs/plans/TRAJECTORY_OUTCOME_PLAN_2026-10-01.md` (2026-10-01; `7f69231`). Next: physical M1 measurement and independent-site M2 capture.

## 7. Current Priority

**M1 — measured D435 extrinsics.** Required values: colour-lens height, forward/lateral offsets, pitch/roll/yaw, uncertainties, date and raw readings. `config/field/camera/j100_0751_d435_mount_MEASURED_TEMPLATE.json` is intentionally null. **BLOCKED_HUMAN** for physical measurement; estimated and wrong-control runs are only sensitivity tests. Evidence: `docs/field/D435_MOUNT_MEASUREMENT_PROTOCOL.md`, `results/20261011_camera_calibration_check/estimated_vs_control/calibration_check.json` (2026-10-10 EDT; uncommitted over `7f69231`). Next: finish software checks, then measure on stationary robot.

## 8. Completed Work

| Status | Evidence; date/commit; result and meaning; next dependency |
|---|---|
| ✅ Real capture/patch checks | `results/20261009_s3_verification/VERIFICATION.md`; 2026-10-09/10, `7f69231`: checked frame/reading/patch alignment and exclusions; supports local data quality, not global navigation. Next: independent site. |
| ✅ Real paired-view experiment | `results/20261010_s3_front_camera/TABLE1.md`; 2026-10-10, `bbedf04`: paired block CIs do not show an overall Mz UAV advantage. Next: measured mount rerun. |
| ✅ Simulation positive control and E5 | `results/20261006_sprint/FINAL_REPORT.md`; 2026-10-06, `7f69231`: validated synthetic aerial response and fixed-route vibration avoidance, not real-robot planner performance. Next: staged simulation ablation. |
| ✅ Mz calculation implementation | `ml/terrain_costs/labels.py`, `scripts/field/build_trajectory_labels.py`; 2026-10-04 onward, `7f69231`: Welch band power then `log1p`, real band 1–20 Hz. Next: new field labels. |

## 9. Active Work

| Status | Evidence; date/commit; result and meaning; next dependency |
|---|---|
| ✅ M1 software readiness | `scripts/field/front_camera_model.py`, `scripts/field/check_front_camera_calibration.py`, `results/20261011_camera_calibration_check/`; 2026-10-10 EDT, uncommitted over `7f69231`: six-value loader, empty-template rejection, legacy projection parity, nonzero lateral/yaw and CLI help checked; 94-pair control saved. A pre-existing KB entry reports 9,176-patch recut, not repeated this session. Next: measured values; no further estimate can close M1. |
| 🟡 M2 protocol | `docs/field/JACKAL_MULTISITE_TERRAIN_PROTOCOL.md`, `config/field/multisite_passes_TEMPLATE.csv`; 2026-10-10 EDT, working-tree preparation over `7f69231`: independent-site/run design, sensor/quality/split gates and human-only motion specified; no new field data. Next: human-run collection. |
| 🟡 M3 input builder | `scripts/field/build_lidar_patch_features.py`, `results/20261010_lidar_mz_readiness/README.md`; 2026-10-10 EDT, working tree over `7f69231`: nominal static TF found; a fixed pre-traversal scan rule yielded 1,423/1,427 valid S1 and 1,241/1,241 valid S2 patch feature rows. Four footprint plots look plausible, but no physical extrinsic/tilt validation or Mz model exists. Full S3 conversion was not run: the existing ROS replay converter leaves a temporary points bag and only ~23 GB remained. Next: bounded conversion with storage preflight, then grouped geometry-only evaluation; gate NOT TESTED. |
| 🟡 M5 preparation | `docs/field/AERIAL_REGISTRATION_PROTOCOL.md`; 2026-10-10 EDT, working-tree protocol over `7f69231`: local/global frames, held-out marker tests, uncertainty and invalid-cell rules specified; no new global registration. Next: measured markers/RTK or improved independently checked offline fit. |
| ✅ M6 telemetry audit, 🔴 SoC | `results/20261010_energy_telemetry_audit/README.md`; 2026-10-10 EDT, working-tree synthesis of `results/20261006_battery_model/RESULTS.md` (run at `27f708b`): V·I is an operational measured terminal-energy estimate; BMS charge/percentage fail coulomb consistency, and motor-current transfer is a measurement identity. Next: independent meter/multispeed pre-drive energy test. |
| 🟡 M9–M11 preparation | `docs/plans/STAGED_PLANNER_ABLATION_PROTOCOL.md`, `ml/costmap/multiobjective.py`; 2026-10-10 EDT, working tree over `7f69231`: P0–P4 dependencies, fail-closed route conditions and matched-outcome package specified. Existing defaults for clearance, tilt and energy are placeholders; no safety implementation or new ablation was validated. Next: measured/validated layers, hard-gate tests, then untouched-layout simulation. |

## 10. Blocked Work

| Status | Evidence; date/commit; result and meaning; next dependency |
|---|---|
| 🔴 M1 BLOCKED_HUMAN | measured template remains null, `docs/field/D435_MOUNT_MEASUREMENT_PROTOCOL.md`; 2026-10-10 EDT, uncommitted over `7f69231`. No calibration value may be invented. Next: stationary physical measurement. |
| 🔴 M2 independent-site PASS | `results/20261008_jackal_s3_drone_patches/v3_r1_to_r2_Mz/GATE_REPORT.md`; 2026-10-10, `7f69231`: R1→R2 Mz models did not beat constant. Next: new independent multi-surface data. |
| 🔴 M5 global deployment | `results/20261010_s3_deployment/DEPLOYMENT_PACKAGE.md`; 2026-10-10, `7f69231`: 6–26 m disagreement; WGS84 route commands are unusable. Next: surveyed markers/GCP or RTK and uncertainty gate. |
| ❌ Simulation physical energy | `results/20261003_power_model/validation_results/RESULTS.md`; 2026-10-06, `7f69231`: wheel signal failed registered physics tests; cannot train a measured simulated energy branch. Next: separate energy validation. |

## 11. Pending Human Actions

1. 🔴 Measure the *stationary* Jackal D435 colour-lens pose using `docs/field/D435_MOUNT_MEASUREMENT_PROTOCOL.md`; 2026-10-10 EDT, uncommitted over `7f69231`. Result expected: six measured values plus uncertainties and provenance; dependency: M1 measured rerun.
2. 🔴 Later, have a human operator collect independent multi-surface passes under `docs/field/JACKAL_MULTISITE_TERRAIN_PROTOCOL.md`; 2026-10-10 EDT, working-tree protocol over `7f69231`. No AI robot motion; dependency: M2 gate.
3. 🔴 Later, obtain surveyed markers/GCP or RTK for global registration, and separately authorize any physical route experiment; `results/20261010_s3_deployment/DEPLOYMENT_PACKAGE.md`, 2026-10-10, `7f69231`. Dependency: M5/M12.

## 12. Experiment Registry

| ID/domain | Evidence; date/commit; result and interpretation; next dependency |
|---|---|
| S2/real | `experiments/20261004_jackal_outdoor_s2/SESSION_NOTES.md`, `results/20261004_jackal_s1_s2_labels/README.md`; 2026-10-04, `6768ae1`: grass-out versus prior asphalt Mz +0.33, confounded by day/site. Next: M2. |
| S3/real | `experiments/20261007_jackal_outdoor_s3/SESSION_NOTES.md`, `results/20261009_s3_verification/VERIFICATION.md`; 2026-10-07/10, `0f4b5f7`: 952 verified aerial patches. Next: M1/M2/M3. |
| Table I/real | `results/20261010_s3_front_camera/TABLE1.md`; 2026-10-10, `bbedf04`: 885 paired patches, no reliable whole-set UAV Mz advantage. Next: M1. |
| Addenda E/F/real | `results/20261010_s3_front_camera/FUSION_SENSITIVITY.md`, `results/20261010_s3_route_level/RESULTS.md`; 2026-10-10, `62d24d8`/`7f69231`: within-area energy gain not confirmed on R2; 14 route chunks, no within-field ranking. Next: M2/M6. |
| E5 and seed-4/sim | `results/20261006_sprint/FINAL_REPORT.md`, `results/20261007_time_area_gate/RESULTS.md`; 2026-10-06/07, `7f69231`: aerial/safe-route positives, but time/stall/area gates fail on fresh layout. Next: M11. |

## 13. Validation Gates

| Gate | Current state; evidence; date/commit; interpretation; next dependency |
|---|---|
| M1 measured paired rerun | 🔴 BLOCKED_HUMAN; `config/field/camera/j100_0751_d435_mount_MEASURED_TEMPLATE.json`; 2026-10-10 EDT, uncommitted over `7f69231`; requires documented six-value geometry, same patch/block IDs where possible, visual QA and paired bootstrap. Next: human measurements. |
| M2 independent terrain | 🟡 **existing-data test done** (Addendum H/H1, preregistered): train s3 → test s1 (asphalt, 26 Sep) + s2 (grass, 4 Oct), front camera. Mω: ResNet18/DINOv2/DINOv3 **PASS** vs constant; Mz: ResNet18 **INCONCLUSIVE** (−0.009 [−0.020, +0.001]), DINOv2/DINOv3 **PASS**; none beats the s3 surface oracle; within-session Spearman ≈ 0. The s3 surface oracle itself transfers (Mz −0.051 [−0.069, −0.034]). `results/20261011_independent_sites/RESULTS.md`; 2026-10-11, uncommitted over `7f69231`. Remaining gap: drone-view and gravel transfer need new sites. |
| M3 LiDAR→Mz | ❌ **evaluated, FAIL** (Addendum H): ridge on look-ahead VLP-16 geometry, train s3 → test s1+s2: Mz +0.059 [+0.033, +0.086] vs constant (worse); Mω inconclusive; within-s3 block folds inconclusive. Packets decoded with the validated `scripts/field/decode_velodyne_scans.py` (0.09 mm median vs official node). `results/20261011_lidar_baseline/RESULTS.md`; 2026-10-11, uncommitted. M4 (RGB+LiDAR) is not justified while LiDAR alone adds nothing. |
| M4 RGB+LiDAR | ⬜ no evaluated result; `results/20261010_s3_front_camera/FUSION_SENSITIVITY.md`; 2026-10-10, `62d24d8`; existing fusion is **drone+front RGB**, not LiDAR. Next: M3. |
| M5 registered prior | 🔴 global gate failed; `results/20261010_s3_deployment/DEPLOYMENT_PACKAGE.md`; 2026-10-10, `7f69231`; local maps are not WGS84 navigation maps. Next: registration protocol/measurements. |
| M6 battery energy | 🟡 **PARTIAL** (`scripts/field/energy_audit.py`, `results/20261011_energy_audit/README.md`, 2026-10-11): MCU and BMS currents are one sensor; ∫I dt is 2.1–3.4× the BMS charge drop in all 4 recordings (absolute scale unresolved); motor-driver vs MCU drive power agree within 3 % (relative energy supported); R_int 0.069–0.080 Ω consistent. Agrees with `results/20261010_energy_telemetry_audit/README.md`. Next: wall-meter recharge or BMS %/voltage at known points (human). |
| M7–M8 outcomes | 🟡 simulated labels and selected predictors; `results/20261007_time_area_gate/RESULTS.md`; 2026-10-07, `7f69231`; time/stall/strict-area gates failed. Next: validated feature inputs and frozen new layout. |
| M9–M11 planner | 🟡 fixed-goal simulation only; `results/20261006_step6_planner_drives/RESULTS.md`; 2026-10-06, `7f69231`; vibration benefit but time trade-off failed. Next: hard-gate audit and matched ablation. |
| M12 real execution | ⬜ no driven planned route; `results/20261010_s3_deployment/DEPLOYMENT_PACKAGE.md`; 2026-10-10, `7f69231`; human authorization and motion required. Next: M1/M2/M5/M9–M11 prerequisites. |

## 14. Supported Claims

- ✅ Within this one real area, aerial and front RGB predict Mz better than a training-fold constant in selected grouped tests; neither is established as better than a surface oracle. `results/20261008_jackal_s3_drone_patches/v4_blocks_Mz/GATE_REPORT.md`, `results/20261010_s3_front_camera/TABLE1.md`; 2026-10-10, `7f69231`. Next: M2.
- ✅ Tested camera-mount **estimates** do not change the overall UAV/front Mz verdict; they do not replace a physical measurement. `results/20261010_s3_front_camera/FUSION_SENSITIVITY.md`; 2026-10-10, `62d24d8`. Next: M1.
- ✅ An offline, local-coordinate cost-map/route package exists; it has not been field-driven. `results/20261010_s3_deployment/DEPLOYMENT_PACKAGE.md`; 2026-10-10, `15e6bb9`. Next: M5/M12.

## 15. Unsupported Claims

- ✅ (added 2026-10-11; CORRECTED same day by the data audit: s1/s2 reuse the s3 ground, so this is CROSS-DAY, SAME-SITE) Surface-level cross-day transfer and a cross-day DINO advantage: front-camera models trained on s3 beat the constant on s1+s2 for Mω (all three) and Mz (DINOv2/DINOv3); DINOv3 − ResNet18 Mz −0.017 [−0.027, −0.008], Mω −0.009 [−0.013, −0.006]. `results/20261011_independent_sites/RESULTS.md`, uncommitted. Not drone imagery; not beyond the surface oracle.
- ❌ Within-surface Mz ranking, beating the surface oracle, drone-view independent-site generalization, or DINO superiority within one site: `results/20261008_jackal_s3_drone_patches/v4_blocks_Mz/GATE_REPORT.md`, `v3_r1_to_r2_Mz/GATE_REPORT.md`; 2026-10-10, `7f69231`. Next: M2.
- ❌ Real LiDAR→Mz (evaluated 2026-10-11: FAIL, `results/20261011_lidar_baseline/RESULTS.md`) or RGB+LiDAR improvement: `scripts/field/build_trajectory_labels.py`, `results/20261010_s3_front_camera/FUSION_SENSITIVITY.md`; 2026-10-10, `7f69231`. Next: M3/M4.
- ❌ Globally navigable aerial prior, physically measured front extrinsics, validated simulation battery energy, or real autonomous/resource-aware performance: `results/20261010_s3_deployment/DEPLOYMENT_PACKAGE.md`, `results/20261003_power_model/validation_results/RESULTS.md`; 2026-10-10, `7f69231`. Next: M1/M5/M6/M12.

## 16. Known Risks

| Risk | Evidence; date/commit; result/interpretation; next dependency |
|---|---|
| Leakage | `results/20261008_jackal_s3_drone_patches/PROTOCOL.md`; 2026-10-08/10, `7f69231`: nearby patch windows overlap and must share a run/site/block split; normalize on train only, freeze tests before tuning, bootstrap independent groups. Next: M2–M4 protocols. |
| Sensor and geometry | `experiments/20261007_jackal_outdoor_s3/SESSION_NOTES.md`, `docs/knowledge_base/data_pipeline.md`; 2026-10-07/10, `7f69231`: IMU TF double parent, estimated D435 mount, metre-level GNSS. Next: M1/M5. |
| Planner safety defaults | `ml/costmap/multiobjective.py`, `docs/plans/STAGED_PLANNER_ABLATION_PROTOCOL.md`; 2026-10-10 EDT, working tree over `7f69231`: missing clearance defaults to infinity, missing tilt to zero, hard tilt limit to infinity and energy to a placeholder. These are prototype defaults, not proof a path is safe. Next: M9 explicit fail-closed gate before any deployment claim. |
| Energy naming | `docs/field/PAPER_INPUTS_OUTPUTS.md`, `results/20261003_power_model/validation_results/RESULTS.md`; 2026-10-04/06, `7f69231`: `E_motor_J` is a motor-current proxy and simulated `Mp_sim` failed physics gates; neither may silently become battery E. Next: M6. |
| Storage/provenance | `git status --short`, `df -h .`; 2026-10-10 EDT, working tree over `7f69231`: many untracked raw/result artifacts; never clean or stage large data. Next: inspect specific evidence before reuse. |

## 17. Git / Reproducibility Status

At creation: `main` / `7f69231`; 2 tracked modified files (pre-existing camera work), about 979 untracked status entries, including recordings and model/result artifacts. The pasted checkpoint's “no tracked changes” is stale. User explicitly forbids commits/pushes for this task; no commit or push will be made. Keep raw data in place, record Git SHA and domain for every future experiment, and preserve failed outputs. Evidence: `git status --short`, `git log -n 10`, `git diff`; 2026-10-10 EDT. Next: verify and record each new artifact under its output folder.

## 18. Next Single Action

**2026-10-13 (D-017):** start R1 (resource monitor) and R2 (map and discovered-area definition) in HERCULES.
The paragraph below was the next action before the pivot. M1 (D435 measurement) stays open as a human item.


Draft the **final report from existing evidence** (closing plan C6, user decision 2026-10-11: "try on existing data"): sessions 1–3, C1 front-camera cross-site test, C3 LiDAR FAIL, C4 energy PARTIAL, Table I on the estimated mount. Output: `results/20261011_final_report/`. The D435 measurement (M1/C2) stays the only human-blocked item; when values arrive, rerun Table I on the GPU. Field session 4 only if the user judges the results unsatisfactory (`docs/plans/FIELD_SESSION4_PROTOCOL_2026-10-14.md`, on hold).

## 19. Final Completion Checklist

| Check | State; evidence; date/commit; result/meaning; next dependency |
|---|---|
| Camera calibration documented | 🔴 template null; `config/field/camera/`; 2026-10-10 EDT, uncommitted/`7f69231`; no measured mount. Next M1. |
| Terrain generalization evaluated | 🟡 front camera train s3 → test s1+s2 (other days, SAME sites — data audit 2026-10-11): Mω PASS all models; Mz DINOv2/DINOv3 PASS, ResNet18 INCONCLUSIVE; no model beats the transferred surface oracle; `results/20261011_independent_sites/RESULTS.md`; 2026-10-11, uncommitted over `7f69231`. Drone R1→R2 Mz still FAIL. Next: report as surface-level generalization only. |
| RGB model evaluated | ✅ `results/20261010_s3_front_camera/TABLE1.md`; 2026-10-10, `bbedf04`; real within-area evaluation. Next M1/M2. |
| LiDAR model evaluated; RGB+LiDAR evaluated | 🔴 LiDAR geometry ridge evaluated: cross-session Mz FAIL (+0.059 [+0.033, +0.086]), within-s3 INCONCLUSIVE; ⬜ RGB+LiDAR deferred (C3 did not pass); `results/20261011_lidar_baseline/RESULTS.md`; 2026-10-11, uncommitted over `7f69231`. |
| Aerial prior produced; registration uncertainty quantified | 🟡 `results/20261010_s3_deployment/DEPLOYMENT_PACKAGE.md`; 2026-10-10, `15e6bb9`; local map exists, global errors 6–26 m. Next M5. |
| Energy validated or explicitly blocked | 🟡 PARTIAL: relative motor/drive energy supported (motor vs MCU within 3 %), absolute scale unresolved (∫I dt 2.1–3.4× BMS charge drop); `results/20261011_energy_audit/README.md`; 2026-10-11, uncommitted over `7f69231`. Next: BMS %/voltage or wall-meter check (human). |
| Trajectory predictions implemented | 🟡 `results/20261007_time_area_gate/RESULTS.md`; 2026-10-07, `7f69231`; some heads fail frozen gates. Next M7/M8. |
| Safety gate; staged planner | 🟡 planner fails closed (missing clearance/tilt raises, tip angle blocked, NaN tilt blocked; 41 tests; 5 saved plans reproduce); offline real-map route sheet with safety gate `results/20261011_route_test_prep/r1/`; 2026-10-11, uncommitted over `7f69231`. Simulation prototype only; no staged real drive. |
| Simulation ablation complete | ⬜ `results/20261007_time_area_gate/RESULTS.md`; 2026-10-07, `7f69231`; no supported P0–P4 ablation. Next M11. |
| Real Jackal protocol complete; real validation performed/unavailable | 🟡 protocol in preparation, ⬜ planned-route drive; `docs/field/PAPER_INPUTS_OUTPUTS.md`; 2026-10-10 EDT, `7f69231`. Next M12/human. |
| Failures documented; thesis claims match evidence; repository reproducible | 🟡 `results/20261007_time_area_gate/RESULTS.md`, `results/20261010_s3_route_level/RESULTS.md`; 2026-10-10, `7f69231`; failed gates are preserved, final thesis audit still open. Next final evidence review. |

### Execution log

- **2026-10-10 EDT, baseline `7f69231`:** Master tracker created from local evidence. Existing camera code and artifacts were found uncommitted. M1 remains `BLOCKED_HUMAN`; no measured values supplied.
- **2026-10-10 EDT, baseline `7f69231`:** M1 software readiness checked: estimated six-value config loaded, null measured template rejected, camera projection matched the prior formula with zero lateral/yaw, and nonzero lateral/yaw changed the pose. Both camera CLIs responded to `--help`; 42 existing label/battery tests passed with pytest plugin autoload disabled. Output: existing `results/20261011_camera_calibration_check/` plus this record. Next: measured mount values.
- **2026-10-10 EDT, baseline `7f69231`:** M2 independent-site protocol and pass-log template prepared at `docs/field/JACKAL_MULTISITE_TERRAIN_PROTOCOL.md` and `config/field/multisite_passes_TEMPLATE.csv`; M3 inventory at `results/20261010_lidar_mz_readiness/README.md`; M5 registration protocol at `docs/field/AERIAL_REGISTRATION_PROTOCOL.md`; M6 telemetry audit at `results/20261010_energy_telemetry_audit/README.md`. No new field data or model metrics. Next: human measurement/collection for gates; pre-traversal LiDAR alignment requires verified extrinsics.
- **2026-10-10 EDT, baseline `7f69231`:** M3 nominal transform found in S2 TF/URDF. New offline builder extracted 1,423/1,427 valid S1 and 1,241/1,241 valid S2 pre-traversal feature rows into `results/20261010_lidar_mz_readiness/`; four saved alignment plots reviewed, with patch footprints ahead in the scans. Two explicitly synthetic geometry tests plus 42 existing tests passed (**44 total**). This is input preparation only, not a LiDAR→Mz PASS. Next: S3 conversion, physical/visual alignment checks, independent-site data. Graphify was rebuilt after source changes and reported 271 matching source hashes on its freshness check.
- **2026-10-10 EDT, baseline `7f69231`:** M9–M11 source/protocol audit found default planner clearance/tilt/energy placeholders. `docs/plans/STAGED_PLANNER_ABLATION_PROTOCOL.md` now defines hard rejection and P0–P4 prerequisites. No planner code, route, simulation or robot command changed. Next: only implement/score hard safety on validated layers; no P3/P4 claim while energy/risk/area gates fail.
- **2026-10-10 EDT, baseline `7f69231`:** Checked S3 conversion readiness. The 9 GB-scale bags are available, but `convert_velodyne_packets.sh` records an additional temporary MCAP and retains it; filesystem free space was ~23 GB. Full conversion was deferred to avoid risking existing evidence. Next software action: bounded-window conversion with an explicit free-space gate; physical M1 measurement remains the next research gate.
- **2026-10-11 UTC, coordinating session (user: "work till end of the project"; closing plan `/home/holetown/.claude/plans/okay-evalauate-my-project-generic-russell.md`, end 23 Oct):** existing-data independent-site tests preregistered (PROTOCOL.md Addendum H/H1) and run. M2 front-camera: Mω PASS (all), Mz DINO PASS / ResNet18 INCONCLUSIVE, none > surface oracle; sensitivity with the raw s2 mount gives the same pattern. M3 LiDAR→Mz FAIL cross-session. M6 PARTIAL (relative energy only). S3 bags downloaded and SHA-checked; VLP-16 decoded directly (validated). C5 route sheet (`scripts/field/route_sheet.py`, `results/20261011_route_test_prep/`) shows the mapped S3 corridor offers only within-asphalt route choices, so a physical drive there would test the known-null within-surface ranking; deferred. Field session 4 protocol `docs/plans/FIELD_SESSION4_PROTOCOL_2026-10-14.md` kept on hold by the user's decision (existing data first). No commit, no push.
- **2026-10-11:** Planner fail-closed fix (`ml/costmap/multiobjective.py`, knowledge base evaluation.md). Section 18 moved to the final report (user: work on existing data; session 4 on hold). M1 still `BLOCKED_HUMAN`.
- **2026-10-11 (data audit):** `results/20261011_data_audit/AUDIT.md`. C1-front is cross-day, same-site (not cross-site); same-spot label repeatability is low (Mz r 0.08–0.30); timing offsets ≤ 5 cm. Claims reworded in the final report.

## CODE HEALTH / REGRESSION AUDIT

2026-10-11 (America/Toronto), baseline Git `146e71fc95bbb950a184d45264e01b7d46e78ea5`, main.
Report/output folder: `results/20261011_code_health_audit/REPORT.md`.

- **Status PARTIAL:** no new scientific regression found in selected golden checks; not a whole-stack or field-safety certification.
- **Tests:** baseline 390 passing / 2 skipped after recovering pre-existing pytest collection/setup problems; final 406 passing,
  0 failures/errors / 2 skipped. Initial two collection errors and 42 setup errors retained in audit logs. 285 Python syntax,
  13 shell syntax and five config JSON checks pass. ROS motion/lifecycle tests intentionally not executed.
- **Fixed:** invalid/non-finite calibration values, silently truncated front-camera session lists, paired-manifest overwrite,
  stale 1–30 Hz recorder metadata, misleading passive-tool README. Reliable offline test invocation documented.
- **Scientific behavior:** NO INTENDED SCIENTIFIC BEHAVIOR CHANGES for valid existing inputs. New invalid inputs are rejected;
  existing paired output destinations are refused; future recorder metadata declares 1–20 Hz. Historical labels/configs untouched.
- **Evidence unchanged:** 88 reference hashes; 885 pair identities; real raw Mz window; real LiDAR patch; three models × three
  seeds' saved RMSE/MAE; two real-map routes cell-identical. Full recut, model retraining and hardware validation not repeated.
- **Remaining debt:** planner missing-layer/default boundary limitations; other overwrite-prone writers; spatial independence,
  DINOv3 pinning, calibration/packet boundaries and absolute energy/global registration. Details in FINDINGS.md (ten items).
- **Recommendation:** fix remaining safety/reproducibility regressions before new experiments that depend on them. Existing
  evidence remains available for offline reporting. No commit or push (explicit user instruction).

## SOFTWARE SAFETY HARDENING

2026-10-11 (America/Toronto), `main` / `146e71fc95bbb950a184d45264e01b7d46e78ea5`.
**PASS for the audited software boundaries; physical safety is not certified.**
Report/output folder: `results/20261012_software_safety_hardening/REPORT.md`.

- [x] feasibility gate before path scoring
- [x] exact-tip defect handled (configured value unchanged; equality rejected)
- [x] missing safety layer handled (default refusal; explicit offline fallback recorded)
- [x] unknown cells explicit (including ground attitude, survey and transit readers)
- [x] NaN/Inf rejected
- [x] real global route export blocked for unverified registration
- [x] active outputs protected (writer_inventory.csv: protected/versioned; historical and infrastructure distinguished)
- [x] split overlap checks present (duplicates, keys, targets and empty partitions also rejected)
- [x] energy validity explicit (scientific energy remains PARTIAL)
- [x] model provenance recorded (optional offline revision; historical unknowns remain unknown)
- [x] golden outputs unchanged (88 hashes; Mz, 885 IDs, LiDAR, nine model metrics, two routes)
- [x] no new unexplained test failures (455 passed / 0 failed / 2 skipped; baseline 406 passed)

Safety/error behavior tightened; valid scientific formulas, thresholds, datasets, splits and calibration values unchanged.
No real retraining/downloads, physical motion, driver/CUDA/ROS changes, commit or push. Existing camera/global-registration,
absolute-energy and independent-site limitations remain. Next single milestone: close the existing-data research report
with claims bounded by verified evidence and remaining measurement limitations.

# Current status

## Current check — 2026-10-21 (simulation unless marked)

Project title and the input/output contract were fixed by the user (D-018). Inputs: UAV aerial view, robot
(fixed), sensors (fixed), trajectory reference (x, ẋ). Outputs: time, energy use with remaining battery,
discovered area, traversability (IMU, Δv), risk (LiDAR d_min, gyro tip-over). Definitions:
[`../field/PAPER_INPUTS_OUTPUTS.md`](../field/PAPER_INPUTS_OUTPUTS.md).

| Item | State | Evidence |
|---|---|---|
| Per-segment predictor | height map + speed beats speed for energy (modelled, 86 vs 141 J lane-out) and IMU vibration; area, Δv, d_min, tip-over: no signal from a 4 m patch | `results/20261020_predictor_dem/RESULTS.md` |
| Height map from the UAV photo alone | shape yes (r 0.86), slope no (r 0.09); predictor energy no better than speed | `results/20261020_photo_heightmap/RESULTS.md` |
| Discovered area | LiDAR map while driving = LiDAR label 16/16; explorer predicts area from the goal waypoint only, measured along the path | `results/20261019_live_map/`, `ml/exploration/explorer.py` line 52 |
| Explorer B1/B3/B4 | runs offline and in sim; B4 returned 16/16; online correction 13.5 → 5.7 % energy error | `results/20261015_explorer/`, `results/20261016_online_learning/` |
| Open | area along the path, Δv prediction, LiDAR/gyro risk prediction, degraded modes, B2, R6 ablation, R7 Jackal | `../plans/PROJECT_PLAN.md` (State) |

Entries below are dated history; where they name other outputs (for example bumpiness under traversability), D-018 wins.

## Current check — 2026-10-16

Resource logging, frontier detection, B1/B3/B4 exploration and online-correction code now exist. R1–R6 remain partial: ray-cast visibility, modelled energy, omitted compute score term, missing B2/full ablation and unestablished degraded modes. The October 13 “not started” statement below is historical. [Source-checked status and evidence](../audit/REPOSITORY_STATUS_2026-10-16.md). 32 relevant unit tests passed; existing offline mission CSVs were recounted, not replayed. No new field validation.

## Latest — 2026-10-13: project returns to resource-aware exploration (D-017)
The user moved the active work back to the internship project: resource-aware off-road exploration
([scope](../plans/RESEARCH_SCOPE.md), [work packages R0–R7](../plans/PROJECT_PLAN.md)). The paper reproduction and
DINO comparison below are kept as the aerial-prior component (R0). The resource monitor, frontier detection,
explorer, degraded modes and B0–B4 ablation are not started. No new experiment was run for this change.

## Latest — 2026-10-10: verified v3 data, retrained, deployment prepared (no new session)
Every frame, reading and patch of session 3 verified (`results/20261009_s3_verification/VERIFICATION.md`). v3 = 952
patches. Models beat the constant but never the surface oracle, so the conclusion is unchanged after verification.
Deployment package (maps, cost map, routes; nothing executed): `results/20261010_s3_deployment/DEPLOYMENT_PACKAGE.md`.
No usable global positioning (GNSS and odometry disagree by 6–26 m).

## 2026-10-09 (update): both session-3 drone videos (982 real patches)
All models beat the constant for Mz and Mω, but none beats the surface oracle. The earlier R1-only ResNet18 Mω
advantage did not hold up. On a new grass field (train R1, test R2), Mz fails and Mω passes for ResNet18 only through
level (Spearman 0.12). No DINO advantage. Details: `results/20261008_jackal_s3_drone_patches/RESULTS.md` Addendum A.

## 2026-10-09: first REAL drone-patch training (R1 only) (Jackal session 3)

768 real drone patches matched to measured Jackal readings, 29 spatial blocks, preregistered protocol
(`results/20261008_jackal_s3_drone_patches/RESULTS.md`). **Mz:** every model beats the constant but not the surface
oracle, so the models recognise the surface and nothing finer. **Mω:** ResNet18 beats the constant and the oracle
(−0.0071 [−0.0112, −0.0026]); DINO models do not. No DINO advantage. Limits: one day, one area, one speed, surfaces
not operator-confirmed.

## Latest gate — 2026-10-07

The fresh-layout HERCULES simulation test is complete: 30/30 seed-4 captures (28 completed, two stalled), frozen
before driving. **Stall risk FAILS** against a constant baseline (Brier 0.321 vs 0.066), and **full-route time FAILS**
against the image-free speed head (MAE 3.109 vs 2.450 s on completed drives). Survey-known discovered area was
numerically within ±10% on 10/10 named drives, but its **strict gate FAILS** because three captures failed quality
checks. Secondary d_min passes only 5/10. Eight of 30 captures failed a speed/stall quality gate. All outputs and
limitations: [`results/20261007_time_area_gate/RESULTS.md`](../../results/20261007_time_area_gate/RESULTS.md).

Per-substep simulated power also **FAILS** the retained validation gates; no measured or validated simulated Mp is
available (`results/20261006_sprint/ENERGY_VERDICT.md`). No field Jackal evaluation is established by these Husky
simulation runs. Next: diagnose risk and time residuals, the speed gate and the repeated d_min offset; preregister a
new untouched-layout test before claiming predictive capability.

## Previous simulation and first real-surface labels — update 2026-10-06

**Simulation only unless marked REAL.** Full list with evidence: `results/20261002_paper_completion/FINAL_REPORT.md`
§2b; change log `results/20261006_docs_update/CHANGELOG.md`.
- **E5, stabilised drone camera (verified):** drone beats front camera for every model/metric/protocol; strict S
  +19.0 to +26.6 % (`results/20261003_gimbal_experiment/e1_S/table1/TABLE1.md`; commit baf0862).
- **Protocol-P leak (verified):** 5-fold-by-patch splits leak same-run neighbour labels; the "blur helps" result was this
  leak; leak-free, the drone ResNet18 ≈ surface-type oracle (within-surface ρ ≈ 0). P numbers need the leak caveat
  (`results/20261003_blur_investigation/WORKLOG.md` Steps 9–10; commit 3c55194).
- **Power (Mp):** per-tick wheel-energy counters **not validated** (T0, T3 pass; T1, T2, T4a, T4b, T6, T7 fail;
  `results/20261003_power_model/validation_results/RESULTS.md`; commit bf88127). The later per-substep re-validation
  also failed (`results/20261006_sprint/ENERGY_VERDICT.md`).
- **Planner drives:** ResNet18 / DINOv3 planned paths −95.4 / −95.7 % Mz × m vs same-session straight drives; one
  track, 2–3 drives each, no CI (`results/20261006_planner_models/RESULTS.md`; commit aab7ea6).
- **REAL Jackal (branch `field/jackal-s1-s2-labels-20261004`, not on main):** one grass strip vs one asphalt road,
  grass Mz ≈ 2.2×, motor energy ≈ +60 %; one site per surface, different days, no drone video, no gravel — indicative,
  not a terrain-discrimination result (`results/20261004_jackal_s1_s2_labels/README.md` on that branch).
- No model superiority is established: DINOv2 has the lowest held-out map error as a point estimate (0.195 vs ResNet18
  0.253, no CI; `results/20261005_week08_presentation/model_check/pred_vs_measured.json`, same branch).

## First real outdoor recording — Jackal session 1, 2026-09-26 (analysed 2026-09-28)

Real Jackal `/j100_0751` on asphalt outside 3IT, human joystick teleop only: 45.9 min, 137 GB MCAP
(IMU/odometry 50 Hz, D435 RGB-D 30 Hz, VLP-16, built-in GNSS) kept on the robot. Cleaned dataset in the
private release `field-outdoor-s1-20260926`. Three straight passes at 0.54 m/s (50.6, 58.0, 50.0 m);
vertical-accel band power (1–20 Hz) moving ≈ 720–746× stationary and repeatable across passes and
directions. **One surface only**: surface separation is untested. No UAV video this session.
Deviations: plain `ros2 bag record` (preflight blocked by the `imu_0_link` TF conflict and the
unconfigured camera), D435 driver launched manually. Details:
[experiment](../../experiments/20260926_jackal_outdoor_s1/README.md),
[results](../../results/20260926_jackal_outdoor_s1/README.md),
[readiness check](../../results/20260926_field_readiness/README.md).
Next: second session with 2–3 surfaces and UAV video over visible markers.

## Passive terrain geometry prototype — 2026-09-21

User-requested slope/height/obstacle mapping is implemented in the separate `terrain_geometry` ROS package. Live simulator LiDAR and RViz were checked; ten fixture/ROS tests pass. It produces a 2.5D surface with 3D visualizations and a geometric cost projection. No physical motion or Nav2 integration; field accuracy, motion compensation and navigation acceptance remain unverified. See [usage and limitations](../guides/TERRAIN_GEOMETRY_RVIZ.md).

## Current findings and remediation — 2026-09-21

Read [issue resolution](ISSUE_RESOLUTION_20260921.md) first. DINOv2/DINOv3 and context/earlier-frame selection are implemented; previous model rankings were retracted. Cross-validation failure handling, camera mounting projection and scripted-import provenance are now corrected. Clock alignment, terrain-plane validity and field sensor/paired-data acceptance remain open. Older dated sections below are historical and do not override this update.

## Outdoor recording software preparation — 2026-09-21

User-confirmed equipment: Jackal `/j100_0751`, VLP-16, D435 and DJI Mini 5 Pro.
The passive recorder now requires actual sensor messages, saves exact topic/config/source
snapshots, records static TF with appropriate QoS and audits closed SQLite bags.
The old September 21 outdoor bag was checked read-only and contains only two global
`/tf_static` messages; it is not a usable field recording and remains preserved.
The aerial candidate-ranking X/Y error is corrected and regression-tested.

Validation: 68 focused software tests pass; isolated `resource_aware_bringup` colcon
build succeeds and its 76 tests pass. Tests use explicitly identified fixtures,
offline decoding and a dummy non-ROS recorder process; no live robot/UAV test,
driver changes, physical motion or training occurred.

**Not field-approved or research-ready:** actual field topics/QoS, IMU model/filter/bias,
50 Hz versus 1–30 Hz compatibility, pose/calibration, video synchronization and a real
bag/video-to-patch adapter remain to verify/complete. First next action is a secured
stationary preflight and 60-second smoke recording by the operator on the field laptop.
See [runbook](../guides/JACKAL_OUTDOOR_CAPTURE.md) and
[software evidence](../../experiments/20260921_outdoor_capture_software/README.md).

Earlier dated entries below are retained as historical evidence.

Updated: 2026-09-14. Scope: [UAV-assisted terrain awareness with a DINO extension](../plans/RESEARCH_SCOPE.md). Active work is M1 data readiness plus preparatory label code. Original Phase 1 remains unpassed; this is not a phase-completion announcement.

## Evidence inventory

| Area | Evidence and status |
| --- | --- |
| GitHub | Existing repository includes code, Graphify artifacts, generated assets and historical bags through LFS. Pre-alignment checkpoint: `835a57b`. |
| Frozen Gazebo baseline | Historical stationary P1-A PASS; one 1 m Nav2 action succeeded but P1-B failed its stop-confirmation safety gate. No future Gazebo work per D-012. |
| HERCULES | 2026-09-07 passive CPHusky RPC/ROS smoke test recorded `pass_with_limitations`. UAV/UGV bridge and capture configuration exist; complete stable synchronized terrain dataset not demonstrated. |
| Cesium/vehicle physics | Rendering/load checks recorded; calibrated Drone1 placement improved, Husky instability remains unresolved. See historical status and Cesium plan. |
| Labels | `ml/terrain_costs/labels.py` exists; previous record reports 23 passing synthetic tests. No field-label validation claimed. |
| Dataset/models | No verified paired field aerial dataset or research model results here. M2 pipeline and M3 ResNet18/constant baseline software are now implemented and fixture-tested; DINO remains unimplemented. |
| Field connection | User-supplied other-AI handover reports Humble/Fast DDS, laptop 192.168.131.100 → robot 192.168.131.1, domain 0, cpr-j100-0751 and namespace /j100_0751. This is reported evidence, not independently checked on this desktop. |
| Field sensors/RViz | Handover reports IMU and odometry 50 Hz, scan 10 Hz; battery/GNSS/TF publishers active. RViz uses odom and real time; later handover reports visual confirmation, LiDAR queue drops persist, camera topics absent; GNSS has no valid fix. |
| Field recording | Field commit `06c944c` fetched into a detached desktop checkout. All three supplied hashes, 20,680 messages and 87.023 s duration independently verified; no decode errors. TF/IMU/clock follow-up remains; no physical motion reported. |

## Blockers and next actions

1. Follow up desktop-verified field findings: conflicting IMU TF parents, stationary gyro offset and clock offsets; see the field validation report below. Recorded scans show no large header gaps under the stated check.
2. Verify the actual IMU sampling band: a 50 Hz stream cannot support the paper's full 1–30 Hz label. Document a valid adaptation or obtain suitable sampling before labels.
3. Establish aerial imagery and pose/calibration pairing; no camera or UAV source is yet verified for the field dataset.
4. Resolve HERCULES vehicle physics and assess synthetic label validity before capture claims.
5. Validate the implemented patch/ResNet18 tools on accepted research data, then compare with DINOv2 on the same held-out splits. Resource-aware exploration remains deferred.

The complete earlier chronology is preserved in [archived status](CURRENT_STATUS.md). Earlier claims there that no HERCULES/ML work has started are superseded by later dated evidence. Source experiment files remain unchanged.

## M1–M3 software preparation (2026-09-14)

See [execution record](M1_M3_EXECUTION.md). Read-only inventory of three local historical simulation bags completed. Offline calibrated patch/label generation and separate ResNet18 training/evaluation are implemented with tests and fixture-only smoke outputs. These do not complete M1/M2/M3 research acceptance: field inputs, paired imagery/calibration and an accepted IMU band remain missing. No Git push, simulator launch, physical action or research training occurred.

## Field artifacts independently validated on desktop

[Validation report](../experiments/20260914_field_desktop_validation/report.md): branch `field/jackal-stationary-20260914` at `06c944c`, fetched without merging or changing main. Integrity/decode checks pass. `imu_0_link` appears under two parents; stationary pitch rate averages about -0.041 rad/s; some headers are ahead of storage timestamps. IMU is confirmed 50 Hz; all 870 GNSS fixes are invalid. These findings supersede the earlier “not locally verified” recording status, but not the missing paired dataset or M1–M3 acceptance blockers. No robot action or push occurred.

## Latest user decisions

M4 includes both DINOv2 and DINOv3 against ResNet18/constant baselines (D-015). Both feature adapters remain planned. GNSS is reportedly repaired; the robot is currently indoors. Defer outdoor fix/accuracy verification and leave GNSS configuration unchanged. The earlier bag's invalid fixes remain historical evidence. Next field data must include new human-approved outdoor moving segments paired with calibrated aerial imagery after sensor follow-up; the indoor bag remains useful for diagnostics.

## Stepwise sensor diagnosis

See [Jackal sensor fix plan](../plans/JACKAL_SENSOR_FIX_PLAN.md). Desktop cannot reach the robot on its current network; user confirms the field laptop is connected. Offline analysis found all 863 scan times within the recorded odometry-TF range, with storage-order bracketing wait at most 53.42 ms, and stable gyro offset across three recording segments. Live TF publisher/parameter, clock and device-model evidence is required before any fix is applied. Read-only field collector prepared and syntax checked; no remote changes made.

## Presentation prototype — 2026-09-14

[CPU aerial demo](../experiments/aerial_demo/README.md): **PARTIAL**. Frozen pretrained DINOv2 ViT-S/14, patch embeddings, PCA/K-means, clearly synthetic costs and illustrative image-grid A* pass software smoke checks. Six helper tests pass. Actual UAV capture is blocked: `/drone/camera/downward/image_raw` is advertised but supplied no frames; AirSim ports were not listening and Unreal logs show Play ended. Dimensions remain unknown; source assigns frame `Drone1`. No live UAV result or trained traversability model is claimed. Resume existing Play mode, then run `bash scripts/aerial_demo/run_demo.sh`. This demo made no simulation, Nav2 or GPU configuration changes and no Git push.

## DINOv3 aerial representation prototype - 2026-09-15

**PARTIAL / BLOCKED.** The active UAV nadir topic is `/drone/camera/downward/image_raw` (`sensor_msgs/msg/Image`, one publisher); the preserved input is 1280x1280 `rgb8`, frame `Drone1`, but visual/statistical inspection found a near-uniform blue/sky frame, not representative terrain. Official Transformers DINOv3 classes are installed (`transformers 5.17.0`, `torch 2.10.0+cu128`, CUDA available), but no checkpoint is cached and `facebook/dinov3-vits16-pretrain-lvd1689m` returned HTTP 401 Unauthorized from the Hugging Face resolver. No DINOv3 inference, PCA, clusters or terrain representation claim is made. A configurable frozen spatial-token extractor is ready at `scripts/dinov3_demo/extract_features.py`; simulation configuration was not modified. This is not traversability prediction. Audit: `experiments/dinov3_uav_demo/audit.json`.

## HERCULES ROS rebuild — 2026-09-15

[Local rebuild/startup evidence](../experiments/20260915_ros_rebuild/README.md): pending bringup changes built and installed; 76 existing package tests pass. ROS stack restarted using the HERCULES overlay. Bridge/RViz start, but AirSim ports are closed and the bridge waits for Unreal Play. Live sensor and UAV airborne claims from the handoff are not current verification. Source still includes UAV LiDAR and byte-depth requests; sensor narrowing is incomplete.

## DINOv3 aerial demo — completed 2026-09-15

**PASS.** The prior PARTIAL/BLOCKED entry above is superseded. Root causes for both blockers were found and fixed rather than worked around:

- The HTTP 401 claim did not reproduce: `facebook/dinov3-vits16-pretrain-lvd1689m` loads successfully via `transformers.AutoModel.from_pretrained` in `.venv-terrain` using the desktop's already-accepted Hugging Face token; the 401 almost certainly came from a different environment lacking that cached token. `transformers` was installed and `Pillow` upgraded (9.0.1→12.3.0, pure-Python, required by `transformers`' image utilities) in `.venv-terrain` only; no CUDA/driver change.
- The blank-sky capture was caused by two compounding simulation bugs, both root-caused and fixed: (1) Cesium streams tile detail/collision based on the editor's last-positioned viewport camera, not the AirSim vehicle spawn point — left aimed 361 m away from spawn, this caused unbounded freefall; fixed by `simulation/hercules/cesium/reposition_viewport_over_spawn.py`. (2) AirSim's `FastPhysicsEngine` (used by SimpleFlight/Drone1) latches a multirotor into a permanent frozen "grounded" state on any downward-velocity ground contact, checking only impact *direction*, never *magnitude* or whether a subsequent takeoff command was ever honored — confirmed via direct API calls producing zero position/velocity change under commanded thrust. Full engine fix needs an `AirLib` source patch and plugin rebuild (not done); the practical mitigation used here is commanding takeoff synchronously and immediately after Play, before the vehicle completes its own fall-and-land sequence — confirmed to work.
- Separately, Husky1's LiDAR was found returning 8192/8192 exactly-zero-vector points despite the vehicle resting stably (a gap between simple physics collision, which worked, and the complex/per-triangle `ECC_Visibility` trace AirSim's `UnrealLidarSensor` requires). Fixed by setting the `CityMapCalibrated` Cesium tileset actor's collision profile to `BlockAll` via `simulation/hercules/cesium/check_and_fix_tileset_collision.py`; confirmed after the fix at 8176/8192 non-zero returns.

Command used: `bash scripts/dinov3_demo/run_pipeline.sh experiments/dinov3_uav_demo/input/uav_rgb.png experiments/dinov3_uav_demo/results_live` (the script's own default `--device cuda`). Input: real ROS capture via `scripts/aerial_demo/capture_rgb.py` from `/drone/camera/downward/image_raw` while Drone1 was confirmed hovering stably at 10 m — a road/grass intersection with Husky1 visible in frame (`experiments/dinov3_uav_demo/input/metadata.json` has full provenance: topic, frame, timestamp, sha256). Output: 196 spatial patch tokens (14×14 grid, 384-dim, 4 register tokens correctly excluded via `model.config.num_register_tokens`) in `experiments/dinov3_uav_demo/results_live/`, including a PCA visualization showing spatially coherent, terrain-correlated feature regions (not random noise) and an optional K-means grouping. Device: CUDA (RTX PRO 6000 Blackwell).

**Limitations, stated plainly:** DINOv3 features are a visual representation, not a traversability prediction — no Husky-derived labels have been associated with any patch yet. The AirSim ground-lock bug is mitigated by timing, not fixed at the source; a future session that lands and re-issues commands more than a few seconds later may need the same immediate-takeoff-after-Play workaround, or the actual `AirLib` patch identified but not applied tonight. UAV LiDAR removal and metric-depth conversion were applied to the ROS bridge source but not yet independently re-verified live after this session's restarts.

# Experiment Log

Use this document as the append-only human-readable record of important experiments. The experiment protocol is defined in `docs/EXPERIMENT_PROTOCOL.md`.

## Logging Rules

- Copy the template after the final entry under **Log Entries**, at the end of this file, and use a unique experiment ID.
- Do not edit or delete a completed entry. Append a dated amendment that cites its experiment ID.
- Record failed, aborted, and invalid runs; they are part of the research record.
- Keep raw data immutable and link the corresponding `experiments/`, `rosbags/`, and `results/` paths.
- Use `not_applicable` when a field is outside the run scope and `not_collected: <reason>` when expected data is unavailable.
- Never record an unmeasured value as zero.
- Do not fill in the reference template itself.

## Template

### Experiment: `<experiment_id>`

Status: `planned | completed | aborted | invalid | valid_with_deviations`

Date:

UTC start/end:

Local timezone:

Git commit:

Branch and dirty state:

Platform:

Environment:

Planner:

Baseline: `B0 | B1 | B2 | B3 | B4`

Operator/observer:

#### Objective and Hypothesis

Objective:

Alternative hypothesis:

Null hypothesis:

Independent variable:

Primary metric and expected direction:

Secondary metrics:

Success criteria:

Abort/invalidation criteria:

Planned repetitions and seed:

#### Configuration and Controls

Configuration:

World/map/route and revision:

Initial state/pose:

Mission budget and return reserve:

Sensors, topics, and logging rates:

Controlled variables:

Known uncontrolled variables:

Commands:

Deviations from registered plan:

#### Safety and Approvals

Execution type: `simulation | physical robot | analysis only`

Physical-robot motion approval: `not_applicable | approver, time, and scope`

Safety operator and emergency-stop check:

GPU approval: `absent | approval reference and exact scope`

GPU use/telemetry: `not_collected: GPU approval absent | approved scope and source`

Safety events:

#### Artifacts

Experiment metadata/configuration: `experiments/<experiment_id>/`

Raw ROS bag/telemetry: `rosbags/<experiment_id>/`

Derived results: `results/<experiment_id>/`

Analysis script commit/configuration:

Checksums or manifest:

#### Results

Results:

| Metric | Value | Unit/source/definition |
|---|---:|---|
| Explored area |  | m² |
| Coverage |  | % |
| Mission time |  | s |
| Path length |  | m |
| Total energy |  | J |
| Area per energy |  | m²/J |
| CPU mean / p95 / max |  | %; scope/source |
| CPU time |  | CPU-s |
| GPU mean / p95 / max |  | `%` or `not_collected: GPU approval absent` |
| RAM mean / p95 / max |  | MiB; scope/source |
| Temperature mean / max |  | °C; sensor/source; GPU sensors require approval |
| Success |  | true/false and criterion |
| Interventions |  | count by category |
| Return outcome |  | result or `not_applicable` |

Terminal state and reason:

Intervention timestamps/categories:

Return trigger, completion, and reserve:

Problems:

Data quality limitations:

Post-run validation: `valid | invalid | valid_with_deviations`

Validation reason:

#### Interpretation

Conclusion:

Does the result support the hypothesis?:

Threats to validity:

Next action:

---

## Amendment Template

### Amendment: `<UTC timestamp>` to `<experiment_id>`

Reason:

Original field/value:

Corrected or additional information:

Evidence/artifact reference:

Impact on validation or conclusion:

Author:

---

## Log Entries

Experiment entries begin below; later entries and amendments go after the final existing entry.

### Experiment: `20260826T160836Z_jackal_clearpath-gz_pre-b0_r01`

Status: `completed`

Date: 2026-08-26

UTC start/end: 2026-08-26T16:12:38Z / 2026-08-26T16:21:06Z; preflight began at 16:08:36Z and the process check completed at 16:21:21Z

Local timezone: America/Toronto, EDT (UTC-04:00)

Git commit: `be4c7a6973f164ef05c2bc840db0d38de815054e`

Branch and dirty state: `main`; dirty before the run with existing documentation modifications and untracked documentation/log paths; no simulator code or robot configuration was changed for the run

Platform: simulated Clearpath Jackal J100 (`j100-0000`)

Environment: Ubuntu 22.04.5; ROS 2 Humble; isolated `env -i` Bash shell; only `/opt/ros/humble/setup.bash` sourced; ROS domain 97 with `ROS_LOCALHOST_ONLY=1`

Planner: `not_applicable: simulator smoke test; Nav2 was not started`

Baseline: `pre-B0 Phase 1 infrastructure smoke test`

Operator/observer: Codex under the user's explicit simulation-only task authorization

#### Objective and Hypothesis

Objective: Verify that the packaged ROS 2 Humble Clearpath Jackal simulator starts in Gazebo Fortress, spawns a J100, exposes its core ROS interfaces through `ros_gz`, and shuts down cleanly without using Project-Zero, Nav2, SLAM, physical robots, or motion commands.

Alternative hypothesis: The packaged `/opt/ros/humble` stack can satisfy all applicable smoke-test success criteria with `/etc/clearpath/robot.yaml`.

Null hypothesis: At least one applicable environment, launch, spawn, core-interface, bridge, or shutdown criterion fails.

Independent variable: `not_applicable: single-configuration readiness test`

Primary metric and expected direction: Binary pass of all applicable smoke-test criteria; expected result `PASS`.

Secondary metrics: Package source and version, simulator generation, node/topic presence, sampled topic rates, TF lookup, model list, and process cleanup.

Success criteria: Clean Humble-only launch; `/opt/ros/humble` Clearpath source; Fortress selected; Jackal spawn; `/clock`; TF; odometry; configured LiDAR/IMU/GPS topics; active bridge; clean shutdown; no Project-Zero overlay.

Abort/invalidation criteria: Missing or non-Jackal `robot.yaml`; any Clearpath prefix outside `/opt/ros/humble`; evidence of physical-robot contact; simulator failure; or inability to terminate only the task-owned process group.

Planned repetitions and seed: One smoke test; simulator default seed was not explicitly set or recorded.

#### Configuration and Controls

Configuration: `/etc/clearpath/robot.yaml`, SHA-256 `1dfebdea57c7467f02e3ddc15aaaedbbcc175c4da78eff5c8b6e1d62bc76ac59`; setup path `/etc/clearpath`; namespace `j100_0000`; `clearpath_gz` and `clearpath_simulator` 1.3.3; `ros_gz_sim` 0.244.25; `generate:=false`.

World/map/route and revision: Packaged `/opt/ros/humble/share/clearpath_gz/worlds/warehouse.sdf`; no route or goal.

Initial state/pose: x=0.0 m, y=0.0 m, z=0.3 m, yaw=0.0 rad; spawned model `j100_0000/robot`.

Mission budget and return reserve: `not_applicable: no motion mission or return behavior`

Sensors, topics, and logging rates: VLP-16 LiDAR (`scan` approximately 20.0 Hz and PointCloud2 publisher); IMU (`data` approximately 49.7 Hz and `data_raw`); GPS (`fix`, live sample received); camera `NOT CONFIGURED`; no ROS bag recorded.

Controlled variables: Packaged Humble only; Gazebo Fortress; warehouse world; J100 configuration; localhost-only DDS; task-specific Ignition partition; simulation time; no Nav2, SLAM, RViz, motion publication, or navigation goal.

Known uncontrolled variables: Existing cached Gazebo Fuel assets, GUI/display stack, simulator scheduling, and package-emitted non-fatal warnings.

Commands:

```bash
source /opt/ros/humble/setup.bash
ros2 launch clearpath_gz simulation.launch.py \
  setup_path:=/etc/clearpath \
  world:=warehouse \
  rviz:=false \
  generate:=false
```

The source and launch commands ran inside an `env -i`, non-profile, non-rc Bash process with `ROS_DOMAIN_ID=97`, `ROS_LOCALHOST_ONLY=1`, and Ignition partition `resource_aware_smoke_20260826T160836Z`.

Deviations from registered plan: `generate:=false` was added to prevent writes to the existing `/etc/clearpath` setup; all required generated files already existed. No success criterion was weakened.

#### Safety and Approvals

Execution type: `simulation`

Physical-robot motion approval: `not_applicable: localhost-only ROS domain; simulated hardware selected; no motion command sent`

Safety operator and emergency-stop check: `not_applicable: isolated no-motion simulation`

GPU approval: Normal Gazebo execution was explicitly allowed for this task; GPU inspection, diagnostics, telemetry, installation, and configuration were not authorized.

GPU use/telemetry: `not_collected: GPU inspection and telemetry not authorized`

Safety events: None. No Nav2, SLAM, `cmd_vel` publication, navigation goal, or physical-robot interface was used.

#### Artifacts

Experiment metadata/configuration: This entry and the matching evidence in `docs/environment_audit.md`; no separate `experiments/` directory created for this smoke test.

Runtime launch log: `/home/holetown/.ros/log/2026-08-26-12-12-37-847024-holetown-desktop-133382/launch.log` (5,639 bytes).

Temporary simulator GUI configuration: `/tmp/tmplhkzoqhl.config` (73,250 bytes); generated by the packaged launch and not treated as a durable experiment artifact.

Raw ROS bag/telemetry: `not_collected: no bag required for the bounded smoke test`

Derived results: `not_created: results are the documented readiness classifications`

Analysis script commit/configuration: `not_applicable: direct ROS/Gazebo inspection`

Checksums or manifest: `robot.yaml` SHA-256 above; combined `/etc/clearpath` digest before and after was `bbf9b061f6bef95d3a44f002f79cc43a63a499471ad6620858c072fd136c6b85`.

#### Results

| Required item | Evidence | Classification |
|---|---|---|
| Environment isolation | AMENT contained only `/opt/ros/humble`; contamination scan empty; localhost-only domain 97 | **PASS** |
| Clearpath package source | `clearpath_gz` and `clearpath_simulator` 1.3.3 from `/opt/ros/humble` | **PASS** |
| Simulator generation | Ignition Gazebo Server/GUI 6.18.0; live command used `--force-version 6` | **PASS** |
| Jackal configuration | `/etc/clearpath/robot.yaml`; J100; namespace `j100_0000` | **PASS** |
| Simulator launch | Packaged `warehouse` world loaded and initialized | **PASS** |
| Robot spawn | `create` exited cleanly and Fortress listed `j100_0000/robot` | **PASS** |
| `/clock` | One bridge publisher; approximately 333 Hz | **PASS** |
| ROS nodes and core topics | Expected simulator, controller, state, and bridge nodes plus all required core topics were discovered | **PASS** |
| TF | Namespaced TF/static TF publishers; repeated `odom` to `base_link` lookup succeeded | **PASS** |
| Odometry | Raw approximately 47.6 Hz; filtered approximately 50.1 Hz | **PASS** |
| LiDAR | LaserScan approximately 20.0 Hz; PointCloud2 publisher present | **PASS** |
| IMU | Raw and filtered publishers; filtered output approximately 49.7 Hz | **PASS** |
| Camera | Not declared in the selected robot configuration; no camera topics | **NOT CONFIGURED** |
| GPS | NavSatFix publisher present; one live message received | **PASS** |
| `ros_gz` bridge | State/sensor bridges produced data; command bridge/interface was present but deliberately not exercised | **PASS** |
| Warnings/errors | Non-blocking warnings retained under Problems; no blocking runtime error | **PASS** |
| Clean shutdown | Ctrl-C to foreground session; parent exit 0; no known task PID/process-group remainder | **PASS** |

ROS nodes: `/clock_bridge`, `/j100_0000/cmd_vel_bridge`, `/j100_0000/controller_manager`, `/j100_0000/ekf_node`, `/j100_0000/gps_0_gz_bridge`, `/j100_0000/gz_ros2_control`, `/j100_0000/imu_0_gz_bridge`, `/j100_0000/imu_filter_node`, `/j100_0000/joint_state_broadcaster`, `/j100_0000/joy_node`, `/j100_0000/lidar3d_0_static_tf`, `/j100_0000/odom_base_tf_bridge`, `/j100_0000/platform_velocity_controller`, `/j100_0000/robot_state_publisher`, `/j100_0000/sensors/lidar3d_0_gz_bridge`, `/j100_0000/teleop_twist_joy_node`, `/j100_0000/twist_mux`, `/j100_0000/twist_server_node`, and one internal transform-listener node.

Core topics: `/clock`; `/j100_0000/tf`; `/j100_0000/tf_static`; `/j100_0000/platform/cmd_vel`; `/j100_0000/platform/odom`; `/j100_0000/platform/odom/filtered`; `/j100_0000/sensors/lidar3d_0/scan`; `/j100_0000/sensors/lidar3d_0/points`; `/j100_0000/sensors/imu_0/data`; `/j100_0000/sensors/imu_0/data_raw`; `/j100_0000/sensors/gps_0/fix`.

| Metric | Value | Unit/source/definition |
|---|---:|---|
| Mission time | 508 | s; active simulator interval from first ROS launch output to shutdown signal |
| Path length | `not_collected` | no motion commanded |
| Total energy | `not_collected` | outside smoke-test scope |
| CPU mean / p95 / max | `not_collected` | resource monitoring not started |
| GPU mean / p95 / max | `not_collected: GPU inspection and telemetry not authorized` | not measured |
| RAM mean / p95 / max | `not_collected` | resource monitoring not started |
| Temperature mean / max | `not_collected` | resource monitoring not started |
| Success | `true` | all applicable smoke-test criteria passed |
| Interventions | 1 | planned Ctrl-C shutdown only |
| Return outcome | `not_applicable` | no motion or return behavior |

Terminal state and reason: Completed after collecting all planned runtime evidence; the foreground launch was intentionally stopped with Ctrl-C.

Intervention timestamps/categories: 2026-08-26T16:21:06Z approximately, planned simulator shutdown.

Return trigger, completion, and reserve: `not_applicable`

Problems: Optional joystick `/dev/input/ps4` absent; non-fatal QML/EGL and material warnings; transient controller/plugin/IMU initialization warnings; controller-period warning; repeated `Unknown message type [8]` messages; `ros2 topic hz` wait-set messages when timeout terminated probes. Gazebo's Ctrl-C child exit was reported as `-2`, while the parent launch exited 0 and no task process remained.

Data quality limitations: Single run; no bag; no rate captured for GPS; no high-bandwidth payload inspection; PointCloud2 validated by publisher metadata only; no motion, Nav2, SLAM, localization accuracy, or resource metrics tested.

Post-run validation: `valid_with_deviations`

Validation reason: All applicable success criteria passed and the combined `/etc/clearpath` file-content digest matched before and after; non-blocking warnings are retained for later comparison.

#### Interpretation

Conclusion: The packaged Humble/Clearpath Jackal Fortress baseline is ready at the simulator, spawn, ROS-interface, and bridge level.

Does the result support the hypothesis?: Yes.

Threats to validity: One workstation and one launch; cached world assets; no headless comparison; warnings were not root-caused; no motion or Nav2/SLAM behavior; no camera configured.

Next action: Build the repository-local ROS 2 workspace from the same isolated `/opt/ros/humble` environment.

---

### Experiment: `20260826T164429Z_ros2-workspace_empty-build_r01`

Status: `completed`

Date: 2026-08-26

UTC start/end: 2026-08-26T16:43:52Z / 2026-08-26T16:46:35Z; the build itself started and ended at 16:44:29Z

Local timezone: America/Toronto, EDT (UTC-04:00)

Git commit: `be4c7a6973f164ef05c2bc840db0d38de815054e`

Branch and dirty state: `main`; dirty before validation with existing documentation changes and untracked documentation/log paths

Platform: development workstation; analysis/build validation only

Environment: isolated `env -i` Bash with `--noprofile --norc`; only `/opt/ros/humble/setup.bash` sourced before the build; ROS 2 Humble; Python 3.10.12 at `/usr/bin/python3`

Planner: `not_applicable: repository workspace bootstrap; no ROS node was launched`

Baseline: `pre-B0 Phase 1 infrastructure validation`

Operator/observer: Codex under the user's Phase 1 workspace-build authorization

#### Objective and Hypothesis

Objective: Establish and validate the repository-local ROS 2 workspace without inheriting Conda, `ros2_env`, Project-Zero, or an old ROS workspace overlay.

Alternative hypothesis: An isolated Humble-only shell can discover the current workspace structure, complete the requested colcon build, generate a sourceable local install prefix, and retain `/opt/ros/humble` as its sole underlay.

Null hypothesis: Environment contamination, malformed workspace content, a nonzero build, a missing install prefix, or an incorrect overlay chain prevents the baseline from passing.

Independent variable: `not_applicable: single-configuration infrastructure validation`

Primary metric and expected direction: Build exit code; expected value 0.

Secondary metrics: Local packages discovered and built, generated prefix files, environment prefix ordering, ROS package-list difference, and build diagnostics.

Success criteria: Clean Humble-only shell; valid workspace structure; successful `colcon build --symlink-install`; generated `install/setup.bash`; sourceable local colcon prefix over the `/opt/ros/humble` underlay; no Project-Zero, Conda, or `ros2_env` path; no unrelated package introduced.

Abort/invalidation criteria: Any forbidden environment path, nonzero discovery/build/source result, missing install setup, dependency error, or unexpected package discovery.

Planned repetitions and seed: One deterministic workspace validation; seed not applicable.

#### Configuration and Controls

Configuration: Workspace `/home/holetown/resource_aware_exploration/ros2_ws`; source directory `ros2_ws/src/`; no local package manifests or build descriptors present.

World/map/route and revision: `not_applicable: no simulator or robot process started`

Initial state/pose: `not_applicable`

Mission budget and return reserve: `not_applicable`

Sensors, topics, and logging rates: `not_applicable: no ROS graph interaction`

Controlled variables: Minimal system `PATH`; `/bin/bash --noprofile --norc`; system Python; only the packaged Humble setup sourced; exact requested build command; no package installation or repair.

Known uncontrolled variables: Pre-existing dirty Git worktree documentation state.

Commands:

```bash
source /opt/ros/humble/setup.bash
cd /home/holetown/resource_aware_exploration/ros2_ws
colcon build --symlink-install
source /home/holetown/resource_aware_exploration/ros2_ws/install/setup.bash
ros2 pkg list
```

The commands ran inside isolated, non-profile, non-rc Bash processes. The inherited IDE shell was observed to contain Conda, `ros2_env`, and two Project-Zero overlays, so it was not used for discovery, building, or overlay verification.

Deviations from registered plan: None. No build flag beyond the requested `--symlink-install` was used.

#### Safety and Approvals

Execution type: `analysis only`

Physical-robot motion approval: `not_applicable: no ROS node, simulator, physical-robot connection, command topic, or navigation goal was used`

Safety operator and emergency-stop check: `not_applicable`

GPU approval: `absent`

GPU use/telemetry: `not_collected: GPU approval absent`

Safety events: None. No package installation, `sudo`, storage action, GPU command, simulator, Nav2, SLAM, HERCULES, or physical-robot communication occurred.

#### Artifacts

Experiment metadata/configuration: This log entry and the matching status in `docs/CURRENT_STATUS.md` and `docs/PHASES.md`.

Build state: `ros2_ws/build/` with colcon marker files; no package build subtree because zero packages were discovered.

Install state: `ros2_ws/install/` with generated Bash, sh, zsh, and PowerShell setup/local-setup scripts and prefix utilities.

Logs: `ros2_ws/log/build_2026-08-26_12-44-29/` plus two pre-build discovery logs under `ros2_ws/log/list_2026-08-26_12-43-52/` and `list_2026-08-26_12-43-53/`.

Raw ROS bag/telemetry: `not_collected: no ROS runtime used`

Derived results: `not_created: validation evidence is retained in the generated colcon logs and documentation`

Analysis script commit/configuration: Direct shell inspection at the Git commit above.

Checksums or manifest: `not_collected: generated setup and log paths are recorded above`

#### Results

| Check | Evidence | Classification |
|---|---|---|
| Environment isolation | `ROS_DISTRO=humble`; `ros2=/opt/ros/humble/bin/ros2`; `python3=/usr/bin/python3`; AMENT only `/opt/ros/humble`; Conda and virtualenv variables unset | **PASS** |
| Project-Zero contamination | No Project-Zero or old-workspace component in the build or overlay environment | **NONE** |
| Workspace structure | Empty `src/`; zero manifests/candidate packages; no duplicate or malformed package | **PASS** |
| Packages discovered/built | 0 / 0 | **PASS — empty-workspace baseline** |
| Build | Exit code 0; `Summary: 0 packages finished [0.11s]` | **PASS** |
| Build diagnostics | 0 WARN, ERROR, or CRITICAL records; one display-less desktop-notification failure at DEBUG level | **PASS** |
| Generated install | `install/setup.bash` and other prefix scripts exist | **PASS** |
| Overlay source | Generated chain sources `/opt/ros/humble` and then the local prefix; `COLCON_PREFIX_PATH=/home/holetown/resource_aware_exploration/ros2_ws/install` | **PASS** |
| ROS package discovery | 437 underlay packages before and after sourcing; 0 added and 0 removed | **PASS** |
| Per-package prefix | `not_applicable: no local package exists` | **NOT APPLICABLE** |

Terminal state and reason: Completed normally after the build, generated-prefix, environment, diagnostic, and package-list checks passed.

Problems: The workspace is empty, so no project package was compiled or tested. Colcon emitted a DEBUG-only notification message because the clean shell had no display/DBus session; this did not affect the build or setup generation.

Data quality limitations: This validates empty-workspace plumbing only. Package compilation, dependency resolution for project code, tests, symlink behavior for installed package files, and per-package prefix resolution remain untested.

Post-run validation: `valid`

Validation reason: Every applicable empty-workspace success criterion passed with no forbidden environment path or unrelated package introduction.

#### Interpretation

Conclusion: The repository-local ROS 2 workspace is initialized and its empty Humble-only build/setup baseline passes. No project ROS package exists yet.

Does the result support the hypothesis?: Yes, within the stated empty-workspace scope.

Threats to validity: Zero local packages means the result cannot establish compiler, package dependency, package test, or installed-resource behavior.

Next action: Run a bounded, no-motion SLAM Toolbox validation in the isolated `/opt/ros/humble` Jackal Fortress simulation before starting Nav2.

---

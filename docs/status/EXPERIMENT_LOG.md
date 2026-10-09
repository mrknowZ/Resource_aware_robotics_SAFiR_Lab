# Experiment Log

> Scope update (2026-09-14): [../plans/RESEARCH_SCOPE.md](../plans/RESEARCH_SCOPE.md) governs the active paper/DINO workstream; [CURRENT_STATUS.md](CURRENT_STATUS.md) distinguishes current evidence from historical notes. Earlier phase restrictions and proposed architecture below are retained as historical context, not active scope.


Use this document as the append-only human-readable record of important experiments. The experiment protocol is defined in `EXPERIMENT_PROTOCOL.md`.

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

Post-run validation: `valid | valid_with_deviations | invalid | aborted_for_safety | infrastructure_failure`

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

Experiment metadata/configuration: This entry and the matching evidence in `environment_audit.md`; no separate `experiments/` directory created for this smoke test.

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

Experiment metadata/configuration: This log entry and the matching status in `CURRENT_STATUS.md` and `../plans/PHASES.md`.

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

### Experiment: `20260826T165802Z_jackal_clearpath-gz_slam-pre-b0_r01`

Status: `valid_with_deviations`

Date: 2026-08-26

UTC start/end: valid simulator 2026-08-26T16:58:02Z / approximately 17:07:12Z; SLAM 17:04:05Z / approximately 17:06:43Z; post-shutdown process check completed at 17:07:34Z

Local timezone: America/Toronto, EDT (UTC-04:00)

Git commit: `c2e837e5a7434c5f2461fe745fb814b2ebaccaa0`

Branch and dirty state: `main`; clean before execution and before documentation updates

Platform: simulated Clearpath Jackal J100 (`j100-0000`)

Environment: Ubuntu 22.04.5; ROS 2 Humble; isolated `env -i` Bash with `/opt/ros/humble` plus `/home/holetown/resource_aware_exploration/ros2_ws/install`; Python 3.10.12 at `/usr/bin/python3`; ROS domain 98 with `ROS_LOCALHOST_ONLY=1`; Ignition partition `resource_aware_slam_20260826T165335Z`

Planner: `not_applicable: SLAM pipeline validation; Nav2 was not started`

Baseline: `pre-B0 Phase 1 SLAM integration validation`

Operator/observer: Codex under the user's explicit simulation-only, no-motion task authorization

#### Objective and Hypothesis

Objective: Determine whether installed SLAM Toolbox can consume the simulated J100 LaserScan and odometry/TF stack, publish a minimally sane map and `map→odom`, remain stable without motion, and shut down cleanly.

Alternative hypothesis: SLAM Toolbox 2.6.10 can satisfy every bounded no-motion pipeline criterion when connected to the verified lidar3d-only J100 interfaces without tuning the mapper.

Null hypothesis: A missing/incompatible scan, invalid TF chain, SLAM launch failure, absent map or `map→odom`, blocking runtime error, motion command, or incomplete shutdown prevents the pipeline from passing.

Independent variable: `not_applicable: single-configuration readiness validation`

Primary metric and expected direction: Binary pass of all 12 user-defined integration criteria; expected result `PASS`.

Secondary metrics: Scan and odometry rates, effective parameters, topic endpoints, TF edge rates, occupancy-grid metadata/value counts, node survival, diagnostic log content, and process cleanup.

Success criteria: Clean approved overlay; J100 spawn; suitable LaserScan and odometry; valid robot TF; SLAM launch and scan subscription; `/map`; `map→odom`; no blocking/repeating TF failure; no motion command; clean shutdown.

Abort/invalidation criteria: Environment contamination; PointCloud2-only input; disconnected robot TF; physical-robot evidence; any motion command; simulator/SLAM fatal failure; or inability to stop only task-owned sessions.

Planned repetitions and seed: One bounded readiness run; simulator default seed was not explicitly set or recorded.

#### Configuration and Controls

Configuration: `/etc/clearpath/robot.yaml`, SHA-256 `1dfebdea57c7467f02e3ddc15aaaedbbcc175c4da78eff5c8b6e1d62bc76ac59`; J100; namespace `j100_0000`; Clearpath 1.3.3; SLAM Toolbox 2.6.10; `generate:=false`.

World/map/route and revision: Packaged `/opt/ros/humble/share/clearpath_gz/worlds/warehouse.sdf`, SHA-256 `493b18a64ca97d412564eadbce61f7b359e6eb677eedd60715077a83eef34dd7`; no route or navigation goal.

Initial state/pose: x=0.0 m, y=0.0 m, z=0.3 m, yaw=0.0 rad; spawned model `j100_0000/robot`.

Mission budget and return reserve: `not_applicable: no motion mission or return behavior`

Sensors, topics, and logging rates: `/j100_0000/sensors/lidar3d_0/scan` (`sensor_msgs/msg/LaserScan`, approximately 20 Hz, frame `lidar3d_0_laser`); `/j100_0000/sensors/lidar3d_0/points` (`PointCloud2`, not echoed or consumed by SLAM); raw `/j100_0000/platform/odom`; filtered `/j100_0000/platform/odom/filtered` approximately 50 Hz; `/j100_0000/tf`; `/j100_0000/tf_static`; no ROS bag.

Controlled variables: Packaged Fortress warehouse/J100 baseline; localhost-only DDS; task-specific Ignition partition; stationary spawn; simulated time; no Nav2, RViz, goal, `cmd_vel`, map save, parameter tuning, physical-robot interface, or high-bandwidth payload echo.

Known uncontrolled variables: Simulator scheduling, graphical/display stack, cached Gazebo assets, default simulator seed, and package-emitted startup warnings.

Commands:

```bash
source /opt/ros/humble/setup.bash
source /home/holetown/resource_aware_exploration/ros2_ws/install/local_setup.bash

ros2 launch clearpath_gz simulation.launch.py \
  setup_path:=/etc/clearpath \
  world:=warehouse \
  rviz:=false \
  generate:=false

ros2 run slam_toolbox async_slam_toolbox_node --ros-args \
  -r __node:=slam_toolbox \
  --params-file /opt/ros/humble/share/slam_toolbox/config/mapper_params_online_async.yaml \
  -p use_sim_time:=true \
  -p base_frame:=base_link \
  -p odom_frame:=odom \
  -p map_frame:=map \
  -p scan_topic:=/j100_0000/sensors/lidar3d_0/scan \
  -r /tf:=/j100_0000/tf \
  -r /tf_static:=/j100_0000/tf_static
```

Both foreground sessions used the isolated environment, domain 98, `ROS_LOCALHOST_ONLY=1`, and the task partition above. The installed asynchronous parameter file remained unchanged; SHA-256 `45c1854a72e9fa9b0b1b8b770efd9f81b354867b87bb89eed9ad53b741513f34`.

Deviations from registered plan: A preliminary simulator launch at 16:56:26Z was stopped before validation because the default sandbox denied required localhost DDS sockets. No task process remained. The valid run was repeated outside that socket restriction under the user's authorization. SLAM remained active for approximately 158 seconds rather than the requested approximate 30–60 seconds while the bounded graph, map, TF, stability, and shutdown evidence was collected. No success criterion was weakened.

#### Safety and Approvals

Execution type: `simulation`

Physical-robot motion approval: `not_applicable: localhost-only ROS domain and simulated hardware; no motion command or navigation goal was sent`

Safety operator and emergency-stop check: `not_applicable: isolated no-motion simulation`

GPU approval: Normal Gazebo execution was explicitly authorized by this simulation task; GPU inspection, diagnostics, telemetry, configuration, and separate GPU workloads were not authorized.

GPU use/telemetry: `not_collected: GPU inspection and telemetry not authorized`

Safety events: None. No `cmd_vel`, goal, Nav2, physical-robot interface, package installation, `sudo`, storage action, or GPU inspection/configuration command was used.

#### Artifacts

Experiment metadata/configuration: This entry and the matching status in `CURRENT_STATUS.md` and `../plans/PHASES.md`; no separate repository experiment directory was created.

Simulator launch log: `/tmp/resource_aware_slam_20260826T165335Z.zsc1ZE/ros_logs/2026-08-26-12-58-02-211724-holetown-desktop-141569/launch.log` (5,717 bytes), SHA-256 `e96a0bd9c2228d2d0e62f9473cf278ab1e32c937df54d8f41c201baa0200261b`.

SLAM log: `/tmp/resource_aware_slam_20260826T165335Z.zsc1ZE/ros_logs/async_slam_toolbox_node_143324_1787763845654.log` (469 bytes), SHA-256 `6bf0035117bab97079c17f19ce0a05020ed378870f05c8d6e630e106cb9131b7`.

Raw ROS bag/telemetry: `not_collected: bounded readiness validation used lightweight live probes only`

Derived results: `not_created: summarized map and TF evidence is recorded below`

Analysis script commit/configuration: Inline read-only ROS 2 graph, rclpy occupancy-grid/TF summary probes, and bounded `tf2_echo` commands at the Git commit above.

Checksums or manifest: Robot, world, parameter, and log checksums are recorded in this entry. The combined `/etc/clearpath` file-content digest matched before and after: `bbf9b061f6bef95d3a44f002f79cc43a63a499471ad6620858c072fd136c6b85`.

#### Results

| Required item | Runtime evidence | Classification |
|---|---|---|
| Environment isolation | AMENT only `/opt/ros/humble`; local install in COLCON; no forbidden path; localhost-only domain 98 | **PASS** |
| Simulation | Fortress 6.18.0 loaded `warehouse`; `j100_0000/robot` was listed | **PASS** |
| LaserScan available | `/j100_0000/sensors/lidar3d_0/scan`, LaserScan, frame `lidar3d_0_laser`, approximately 20.0 Hz | **PASS** |
| Odometry | Raw and filtered topics present; filtered approximately 50.0 Hz; live `odom→base_link` TF | **PASS** |
| Pre-SLAM TF | `odom→base_link→chassis_link→default_mount→lidar3d_0_link→lidar3d_0_laser` resolved; no duplicate edge stream observed | **PASS** |
| SLAM launch | `/slam_toolbox` used packaged async mapper plus required interface overrides | **PASS** |
| Scan ingestion | SLAM endpoint subscribed to the LaserScan; the runtime console reported `Registering sensor: [Custom Described Lidar]` | **PASS** |
| Map publication | Sole `/slam_toolbox` publisher on `/map` and `/map_metadata` | **PASS** |
| Map sanity | Frame `map`; 0.05 m; 599×503; 301,297 cells; 7,982 known, 7,890 free, 92 occupied above 50, 293,315 unknown, 0 invalid | **PASS** |
| Map timestamp | Distinct map stamps 464.901 and 469.950 simulated seconds | **PASS** |
| `map→odom` TF | Approximately 49.9 Hz; composed `map→lidar3d_0_laser` lookup succeeded | **PASS** |
| Runtime stability | SLAM alive at the end of the observation; no fatal, extrapolation, or message-filter failure in its log | **PASS** |
| No robot motion commanded | No publish, goal, or motion command was issued; sampled transforms remained at the stationary spawn | **PASS** |
| Clean shutdown | SLAM exit 0, simulator launch exit 0, all recorded PIDs absent, empty task-domain ROS graph | **PASS** |

The TF graph showed five advertised dynamic publishers before SLAM, including nodes that create publishers even when their configured TF output is disabled. A six-second edge sample contained one `odom→base_link` stream at approximately 50 Hz. After SLAM started, one `map→odom` edge stream appeared at approximately 50 Hz. Humble's rclpy callback did not expose publisher GIDs, so unique publisher authority was not proven; the bounded samples found one stream for each reported edge and no TF-conflict warning.

| Metric | Value | Unit/source/definition |
|---|---:|---|
| Mission time | `not_applicable` | no navigation or mapping-performance mission |
| SLAM active time | 158 | s; process log interval, approximately |
| Path length | `not_collected` | no motion command; no trajectory metric recorded |
| Total energy | `not_collected` | outside readiness scope |
| CPU mean / p95 / max | `not_collected` | resource monitor not started |
| GPU mean / p95 / max | `not_collected: GPU inspection and telemetry not authorized` | not measured |
| RAM mean / p95 / max | `not_collected` | resource monitor not started |
| Temperature mean / max | `not_collected` | resource monitor not started |
| Success | `true` | all 12 requested no-motion integration criteria passed |
| Interventions | 3 | preliminary sandbox-attempt shutdown; planned SLAM shutdown; planned simulator shutdown |
| Return outcome | `not_applicable` | no motion or return behavior |

Terminal state and reason: All evidence was collected; SLAM was stopped first with Ctrl-C and exited 0; simulation remained live, then its foreground launch was stopped with Ctrl-C and exited 0. Gazebo's child status `-2` reflects the planned SIGINT.

Intervention timestamps/categories: Approximately 16:56:27Z, aborted sandbox-restricted launch; approximately 17:06:43Z, planned SLAM shutdown; approximately 17:07:11Z, planned simulator shutdown.

Return trigger, completion, and reserve: `not_applicable`

Problems: The packaged async profile warned once that its configured 0.0 m minimum range is below the LiDAR's 0.9 m minimum supported range. The valid simulator retained prior non-blocking diagnostics, including an ERROR-level missing-joystick message for `/dev/input/ps4`, plus warnings for startup IMU free-fall, the renamed control plugin, controller-period mismatch, QML/EGL, and assets. Short bounded `tf2_echo` probes ended while still reporting unknown frames during discovery; separate live TF edge and composed-chain probes subsequently established the chains reported above, but those probe outputs were not retained as standalone artifacts. The preliminary sandbox attempt produced local-socket errors and was terminated before validation. No repeated blocking SLAM TF error occurred.

Data quality limitations: One stationary run; no ROS bag; no map saved; no motion; no mapping coverage/completeness assessment; no localization-accuracy, loop-closure, dynamic-obstacle, or navigation test. Publisher-GID attribution for individual TF edges was unavailable through the installed Humble rclpy API.

Post-run validation: `valid_with_deviations`

Validation reason: All requested success criteria passed, configuration content was unchanged, and cleanup was complete. The preliminary socket-restricted attempt and 158-second SLAM duration are retained as procedural deviations.

#### Interpretation

Conclusion: SLAM Toolbox is compatible with the simulated J100 LaserScan and odometry/TF stack when the actual lidar3d topic, `base_link`, and namespaced TF buses are supplied at runtime. This proves pipeline readiness only, not mapping performance.

Does the result support the hypothesis?: Yes.

Threats to validity: Stationary single run; transient runtime overrides instead of a project-owned configuration; 3D LiDAR-derived LaserScan geometry; no publisher-GID attribution; no motion, navigation, or saved-map evaluation.

Next action: Perform a bounded no-motion Nav2 bringup validation in the same isolated Jackal Fortress simulation, without sending a navigation goal.

---

### Experiment: `20260826T181704Z_jackal_nav2-bringup-preflight_r01`

Status: `aborted`

Date: 2026-08-26

UTC start/end: 2026-08-26T18:17:04Z / 2026-08-26T18:20:30Z

Local timezone: America/Toronto, EDT (UTC-04:00)

Git commit: `c2e837e5a7434c5f2461fe745fb814b2ebaccaa0`

Branch and dirty state: `main`; dirty before this preflight with the three requested documentation updates from the completed SLAM task

Platform: intended simulated Clearpath Jackal J100 (`j100-0000`); no simulator was launched

Environment: Ubuntu 22.04.5; ROS 2 Humble; isolated `env -i` Bash with `/opt/ros/humble` plus `/home/holetown/resource_aware_exploration/ros2_ws/install`; Python 3.10.12 at `/usr/bin/python3`; reserved ROS domain 99 with `ROS_LOCALHOST_ONLY=1`; no ROS graph was started

Planner: `not_started: mandatory configuration STOP gate reached before Nav2 launch`

Baseline: `pre-B0 Phase 1 Nav2 configuration preflight`

Operator/observer: Codex under the user's simulation-only, no-motion validation request

#### Objective and Hypothesis

Objective: Determine whether the installed Clearpath Humble J100 Nav2 profile is appropriate unchanged for the previously verified simulated lidar3d J100 and root-map SLAM pipeline.

Alternative hypothesis: `clearpath_nav2_demos` 1.0.0 provides an unchanged J100 profile that connects to the available LaserScan and SLAM map and is therefore eligible for bounded no-motion launch.

Null hypothesis: The packaged profile assumes unavailable sensor or map interfaces and must not be launched under the task's explicit STOP rule.

Independent variable: `not_applicable: static compatibility gate`

Primary metric and expected direction: Exact match between configured costmap observation topics and the selected robot's available LaserScan; expected result was a match.

Secondary metrics: Package prefixes and versions, available launches, namespace behavior, frame assumptions, costmap structure, map input, and exposed launch arguments.

Success criteria: Clean environment and an appropriate unchanged packaged J100 Nav2 configuration that could consume the existing scan, map, odometry, and TF interfaces.

Abort/invalidation criteria: Any Project-Zero contamination or absence of an appropriate unchanged J100 configuration. The latter criterion was met.

Planned repetitions and seed: One deterministic static preflight; seed not applicable.

#### Configuration and Controls

Configuration: `/etc/clearpath/robot.yaml`, SHA-256 `1dfebdea57c7467f02e3ddc15aaaedbbcc175c4da78eff5c8b6e1d62bc76ac59`; `clearpath_nav2_demos` 1.0.0 J100 profile `/opt/ros/humble/share/clearpath_nav2_demos/config/j100/nav2.yaml`, SHA-256 `9f4393828df40c8d880114995a62666c65bd803be999577f43914a0f19b52007`; launcher `/opt/ros/humble/share/clearpath_nav2_demos/launch/nav2.launch.py`, SHA-256 `254b27a30f83e8c1676c2068487c9a992e857aea08be8b7abd6aae02262e103e`.

World/map/route and revision: Intended packaged `warehouse` world and live SLAM `/map`; neither was started; no route or goal.

Initial state/pose: `not_applicable: simulator not launched`

Mission budget and return reserve: `not_applicable: no navigation mission`

Sensors, topics, and logging rates: Robot configuration declares lidar3d and the previously verified LaserScan is `/j100_0000/sensors/lidar3d_0/scan`; no live sensor was started in this preflight.

Controlled variables: Read-only installed-package inspection; isolated package resolution; no package/configuration edit; no simulation, SLAM, Nav2, AMCL, teleop, goal, velocity publication, physical robot, GPU command, or storage-device/mount operation.

Known uncontrolled variables: Existing dirty documentation state from the prior completed task; installed package contents.

Commands:

```bash
source /opt/ros/humble/setup.bash
source /home/holetown/resource_aware_exploration/ros2_ws/install/local_setup.bash

ros2 pkg prefix nav2_bringup
ros2 pkg prefix clearpath_nav2_demos
ros2 pkg prefix clearpath_gz
ros2 pkg prefix slam_toolbox

find /opt/ros/humble/share/clearpath_nav2_demos -maxdepth 4 -type f -printf '%p\n' | sort
sed -n '1,320p' /opt/ros/humble/share/clearpath_nav2_demos/launch/nav2.launch.py
sed -n '1,420p' /opt/ros/humble/share/clearpath_nav2_demos/config/j100/nav2.yaml
rg -n 'lidar|scan|namespace|base_frame|robot_base_frame|global_frame|odom|map|params|j100|slam|localization' \
  /opt/ros/humble/share/clearpath_nav2_demos \
  /etc/clearpath/robot.yaml \
  /etc/clearpath/sensors \
  /etc/clearpath/platform/config/localization.yaml
```

These ran in an isolated, non-profile, non-rc Bash environment with `PYTHONDONTWRITEBYTECODE=1`. The nominal command below was identified but **not executed**:

```bash
ros2 launch clearpath_nav2_demos nav2.launch.py \
  setup_path:=/etc/clearpath/ \
  use_sim_time:=true
```

Deviations from registered plan: The task stopped before simulator reproduction because the static inspection proved the mandatory Step 3 incompatibility in advance. Continuing through simulation and SLAM would not change that gate and would add unnecessary runtime.

#### Safety and Approvals

Execution type: `analysis only`

Physical-robot motion approval: `not_applicable: no ROS graph or robot interface was started`

Safety operator and emergency-stop check: `not_applicable: static inspection only`

GPU approval: `absent`

GPU use/telemetry: `not_collected: no GPU inspection or workload was authorized or performed`

Safety events: None. No simulation, SLAM, Nav2, lifecycle transition, navigation goal, `cmd_vel`, teleop, physical-robot communication, package installation, `sudo`, configuration change, or storage-device action occurred.

#### Artifacts

Experiment metadata/configuration: This append-only entry and matching Phase 1 status documentation; no repository experiment directory was created.

Raw ROS bag/telemetry: `not_collected: no ROS runtime occurred`

Derived results: `not_created: static compatibility findings are recorded here`

Analysis script commit/configuration: Direct read-only package, YAML, launch, environment, and checksum inspection at the Git commit above.

Checksums or manifest: Robot, J100 Nav2 profile, and Nav2 launcher checksums are recorded above.

#### Results

| Required item | Evidence | Classification |
|---|---|---|
| Environment isolation | All four requested packages resolved from `/opt/ros/humble`; AMENT contained only `/opt/ros/humble`; local COLCON prefix only; no forbidden path | **PASS** |
| Packaged launch inventory | `localization.launch.py`, `nav2.launch.py`, and `slam.launch.py`; no alternative lidar3d J100 Nav2 launch/profile | **PASS — inspected** |
| Namespace and frames | Launcher derives `j100_0000`; config uses `map`, `odom`, and `base_link` | **COMPATIBLE IN PART** |
| Local costmap configuration | 5 m × 5 m, 0.06 m resolution, J100 footprint, static/voxel/inflation layers; voxel scan source is `sensors/lidar2d_0/scan` | **BLOCKED** |
| Global costmap configuration | 0.06 m resolution, J100 footprint, static/obstacle/inflation layers; obstacle scan source is `sensors/lidar2d_0/scan` | **BLOCKED** |
| LaserScan compatibility | Launcher remaps only to `/j100_0000/sensors/lidar2d_0/scan`; selected robot exposes `/j100_0000/sensors/lidar3d_0/scan` | **FAIL — STOP CONDITION** |
| Map compatibility | Costmaps resolve their static-layer map input to `/j100_0000/map`; no packaged remap connects it to the verified SLAM publisher `/map` | **BLOCKED** |
| Launch override support | Only `use_sim_time` and `setup_path`; no scan-topic, map-topic, or parameter-file argument | **MISSING** |
| Simulation | Not launched because the mandatory static gate failed | **NOT RUN** |
| SLAM | Not launched; the earlier validated baseline was not reproduced | **NOT RUN** |
| Nav2/lifecycle servers | Not launched | **NOT RUN** |
| Costmap publication/obstacles | Not launched | **NOT RUN** |
| TF and navigation action | Not evaluated under Nav2 | **NOT RUN** |
| Navigation goal sent | No action invocation occurred | **NO** |
| Motion commanded | No publisher, teleop, or goal command occurred | **NO** |
| Clean shutdown | No task runtime process was started; the final process scan was empty | **NOT APPLICABLE** |

No Nav2 nodes, lifecycle states, costmap topics, or runtime action interfaces existed because the run correctly stopped before launch.

| Metric | Value | Unit/source/definition |
|---|---:|---|
| Runtime duration | `not_applicable` | static inspection only |
| Path length | `not_collected` | no simulated robot or motion runtime |
| Total energy | `not_collected` | outside static-preflight scope |
| CPU mean / p95 / max | `not_collected` | no runtime workload |
| GPU mean / p95 / max | `not_collected: GPU inspection not authorized` | not measured |
| RAM mean / p95 / max | `not_collected` | no runtime workload |
| Temperature mean / max | `not_collected` | not measured |
| Success | `false` | mandatory packaged-configuration compatibility gate failed |
| Interventions | 0 | no process required intervention |
| Return outcome | `not_applicable` | no motion or mission |

Terminal state and reason: Aborted at the explicit Step 3 STOP gate after identifying the exact packaged sensor and map interface incompatibilities.

Intervention timestamps/categories: `not_applicable`

Return trigger, completion, and reserve: `not_applicable`

Problems: The packaged local and global costmaps require `sensors/lidar2d_0/scan`, but the robot has only lidar3d. The launcher hard-remaps only the nonexistent lidar2d endpoint and exposes no scan/map/parameter override. The costmaps resolve their map input to `/j100_0000/map`, with no packaged remap to the verified SLAM publisher `/map`.

Data quality limitations: Static inspection only. No lifecycle, costmap, TF, action-server, stationarity, warning, or runtime-stability evidence was collected. The prior simulation and SLAM results remain separate completed baselines.

Post-run validation: `valid`

Validation reason: The preflight correctly exercised the required STOP rule and produced reproducible static evidence without launching an incompatible navigation stack.

#### Interpretation

Conclusion: The installed Clearpath J100 Nav2 profile is not appropriate unchanged for this lidar3d-only J100 and the previously verified root-map SLAM arrangement.

Does the result support the hypothesis?: No; it supports the null hypothesis.

Threats to validity: No runtime confirmation was attempted by design. A future project-owned compatibility configuration could resolve the static mismatches, but it was outside this task.

Next action: Create and statically review a repository-owned J100 Nav2 compatibility configuration that uses `/j100_0000/sensors/lidar3d_0/scan` for both costmaps and remaps their `/j100_0000/map` input to the verified `/map`; do not launch it until that review passes.

---

### Experiment: `20260826T185501Z_j100_nav2-compat-static_r01`

Status: `completed`

Date: 2026-08-26

UTC start/end: 2026-08-26T18:55:01Z / 2026-08-26T19:04:27Z

Local timezone: America/Toronto, EDT (UTC-04:00)

Git commit: `c2e837e5a7434c5f2461fe745fb814b2ebaccaa0`

Branch and dirty state: `main`; dirty before this task with the three requested documentation updates from the completed SLAM/Nav2-preflight work; this task added the repository-owned package and updated the four requested Phase 1 documents

Platform: intended simulated Clearpath Jackal J100 (`j100-0000`); no simulator or robot process was launched

Environment: Ubuntu 22.04.5; ROS 2 Humble; isolated `env -i` Bash sourced only from `/opt/ros/humble/setup.bash` for dependency checks and build; Python 3.10.12 at `/usr/bin/python3`; no Conda, venv, Project-Zero, or old workspace overlay

Planner: `not_started: static configuration and build only`

Baseline: `pre-B0 Phase 1 J100 Nav2 compatibility artifact`

Operator/observer: Codex under the user's static-only, no-motion task

#### Objective and Hypothesis

Objective: Create and statically validate a minimal repository-owned J100 Nav2 compatibility package that connects the stock Clearpath costmaps to the verified lidar3d LaserScan and root `/map` interface without changing installed Clearpath or robot configuration.

Alternative hypothesis: A configuration with exactly two Clearpath YAML parameter substitutions plus explicit launch remaps can satisfy every requested static compatibility and build criterion while preserving the verified namespace and frame design.

Null hypothesis: Additional tuning, installed-package changes, frame renaming, or unavailable dependencies are required.

Independent variable: Repository-owned lidar/map compatibility layer relative to the unchanged stock Clearpath J100 profile.

Primary metric and expected direction: All ten task success criteria pass; expected result was 10/10 static criteria with no runtime launch.

Secondary metrics: Exact semantic YAML difference count, launch-remap inventory, dependency prefixes, build exit code/stderr, overlay package prefix, source/install hashes, and before/after installed-configuration hashes.

Success criteria: Package exists; installed Clearpath and `/etc/clearpath` remain unchanged; both costmaps use lidar3d LaserScan; root-map handling is explicit; frames and namespaced TF remain compatible; build and package-prefix checks pass; Project-Zero is absent; no runtime node starts.

Abort/invalidation criteria: Missing installed dependency, any unexpected YAML semantic difference, malformed launch/manifest/CMake, unresolved scan or map path, forbidden reference, failed build/prefix check, changed installed configuration, or any runtime node launch.

Planned repetitions and seed: One deterministic static review and build; seed not applicable.

#### Configuration and Controls

Configuration: New `ament_cmake` package `ros2_ws/src/resource_aware_bringup`; stock reference `/opt/ros/humble/share/clearpath_nav2_demos/config/j100/nav2.yaml`, SHA-256 `9f4393828df40c8d880114995a62666c65bd803be999577f43914a0f19b52007`; stock Clearpath launcher SHA-256 `254b27a30f83e8c1676c2068487c9a992e857aea08be8b7abd6aae02262e103e`.

World/map/route and revision: Verified prior SLAM interface `/map` and `/map_metadata`; no world, map publisher, route, or goal was started in this task.

Initial state/pose: `not_applicable: no simulator or robot runtime`

Mission budget and return reserve: `not_applicable: no mission`

Sensors, topics, and logging rates: Statically targeted previously verified `/j100_0000/sensors/lidar3d_0/scan` (`sensor_msgs/msg/LaserScan`, frame `lidar3d_0_laser`); no live sensor or rate was sampled.

Controlled variables: Stock Clearpath parameter values; namespace `j100_0000`; frames `map`, `odom`, and `base_link`; installed Nav2 relative TF remaps; Humble-only build environment; no planner/controller tuning; no package installation; no runtime.

Known uncontrolled variables: Existing dirty documentation changes; generated colcon workspace state from the earlier empty build; existing rosdep cache under `/home/holetown/.ros`.

Commands:

```bash
source /opt/ros/humble/setup.bash

rosdep check \
  --from-paths /home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup \
  --ignore-src

cd /home/holetown/resource_aware_exploration/ros2_ws
colcon build --symlink-install

source install/setup.bash
ros2 pkg prefix resource_aware_bringup
```

These commands ran inside an `env -i`, non-profile, non-rc Bash environment with `PYTHONNOUSERSITE=1` and `PYTHONDONTWRITEBYTECODE=1`. Accepted read-only assertions used PyYAML with duplicate-key rejection, Python `ast.parse`/`compile`, `xml.etree.ElementTree`, `catkin_pkg`, `rg`, `sha256sum`, and `dpkg -V`. No `ros2 launch`, `ros2 run`, ROS graph, or node command was used.

Deviations from registered plan: `ament_xmllint` could not retrieve the package-format XSD in the network-restricted environment; local Python XML syntax, `catkin_pkg` semantic parsing, and the clean build all passed. A supplemental inherited-shell `xmllint --noout` check resolved to the Miniforge executable and passed, but it is excluded from the clean-shell acceptance evidence. An initial rosdep check with a temporary HOME could not see the pre-existing cache and reported uninitialized; the required clean-shell check was repeated with `HOME=/home/holetown`, reading the existing cache, and passed without init/update/install. The owned YAML adds a terminal newline absent upstream; parsed configuration differs only at the two intended leaves.

#### Safety and Approvals

Execution type: `analysis only`

Physical-robot motion approval: `not_applicable: no robot or ROS runtime`

Safety operator and emergency-stop check: `not_applicable: no physical or simulated motion interface was started`

GPU approval: `absent`

GPU use/telemetry: `not_collected: GPU approval absent; no NVIDIA, CUDA, nvcc, or GPU command was run`

Safety events: None. No Nav2, Gazebo, SLAM, lifecycle transition, navigation goal, `cmd_vel`, teleop, physical-robot communication, package installation, `sudo`, GPU action, storage-device action, or installed configuration edit occurred.

#### Artifacts

Experiment metadata/configuration: `ros2_ws/src/resource_aware_bringup/` and this append-only log entry; no separate experiment directory was created.

Raw ROS bag/telemetry: `not_collected: no ROS runtime occurred`

Derived results: Static validation output and colcon logs under `ros2_ws/log/build_2026-08-26_15-01-02/`; no dataset or runtime result was produced.

Analysis script commit/configuration: Inline read-only assertions at the Git commit above; no standalone analysis script was created.

Checksums or manifest: `CMakeLists.txt` `ed344c8d266cf94bfba297ad0d3a76e2429dc1dd75d8b719fdaef30656838097`; `package.xml` `d84fde57b14771d07be1f3ce4864140298e2952e3c1655e2e0ad0d984c2fc0ce`; `config/j100_nav2.yaml` `92fd9a0de6087b309d5d57987d3f68ef5206ffa2f567bfbac56fa6a4fb15ec79`; `launch/j100_nav2.launch.py` `41bef2b6ceb9d95e10efd7f173281ac204d8956856e76e81d9bae3637016baa1`.

#### Results

| Required item | Evidence | Classification |
|---|---|---|
| Package creation | Four requested source files exist under `resource_aware_bringup` | **PASS** |
| YAML validation | Duplicate-safe parse; exact stock semantic comparison found two changed leaves and no others | **PASS** |
| Local LiDAR compatibility | `voxel_layer.scan.topic` is `sensors/lidar3d_0/scan`; FQN costmap remap targets the verified sensor topic | **PASS** |
| Global LiDAR compatibility | `obstacle_layer.scan.topic` is `sensors/lidar3d_0/scan`; FQN costmap remap targets the verified sensor topic | **PASS** |
| Map compatibility | Exact `/j100_0000/map` → `/map` launch remap; no frame rename | **PASS** |
| TF/namespace review | Default `j100_0000`; `map`, `odom`, `base_link`, and scan frame contract preserved; installed relative TF remaps remain namespaced | **PASS** |
| Simulation time | Launch argument retained; default `true` for Phase 1 simulation | **PASS** |
| Dependency/reference checks | Existing rosdep cache reports satisfied; direct and config-required packages resolve from `/opt/ros/humble`; all files exist | **PASS** |
| Forbidden references | No `lidar2d_0`, Project-Zero, home-directory, or temporary-path reference in the new package | **PASS** |
| Build | `Summary: 1 package finished [1min 0s]`; exit 0; package stderr 0 bytes | **PASS** |
| Overlay prefix | `/home/holetown/resource_aware_exploration/ros2_ws/install/resource_aware_bringup`; source/install hashes match | **PASS** |
| Installed Clearpath invariance | Demo tree digest `91867588937f92645f0d228158e5571e65a808187d6a7a6a007037ff2a960915` before/after; `dpkg -V` silent | **PASS** |
| `/etc/clearpath` invariance | Tree digest `3569d1569b1c69ebecbf2158fabbe084ac5f595a24710c0fcae320b95e1718cd` and robot YAML digest `1dfebdea57c7467f02e3ddc15aaaedbbcc175c4da78eff5c8b6e1d62bc76ac59` before/after | **PASS** |
| Runtime launched | No Nav2, Gazebo, SLAM, or robot runtime command was issued | **NO — REQUIRED** |

Exact intentional YAML deviations from stock Clearpath:

```text
local_costmap.local_costmap.ros__parameters.voxel_layer.scan.topic
  sensors/lidar2d_0/scan -> sensors/lidar3d_0/scan

global_costmap.global_costmap.ros__parameters.obstacle_layer.scan.topic
  sensors/lidar2d_0/scan -> sensors/lidar3d_0/scan
```

Exact launch-level compatibility behavior relative to the stock Clearpath launcher:

```text
/j100_0000/local_costmap/sensors/lidar3d_0/scan
  -> /j100_0000/sensors/lidar3d_0/scan

/j100_0000/global_costmap/sensors/lidar3d_0/scan
  -> /j100_0000/sensors/lidar3d_0/scan

/j100_0000/map -> /map
```

The project launcher selects an explicit configurable namespace with default `j100_0000` instead of stock `setup_path`/platform discovery, and defaults `use_sim_time` to `true` instead of the stock launch default `false`. It continues to include the installed `nav2_bringup/navigation_launch.py`, use the owned parameter file, disable composition as stock does, and inherit Nav2's namespaced TF remaps.

| Metric | Value | Unit/source/definition |
|---|---:|---|
| Explored area | `not_applicable` | no runtime |
| Coverage | `not_applicable` | no runtime |
| Mission time | `not_applicable` | no mission |
| Path length | `not_applicable` | no motion |
| Total energy | `not_collected` | analysis-only task |
| Area per energy | `not_applicable` | no area or energy measurement |
| CPU mean / p95 / max | `not_collected` | build telemetry was outside scope |
| CPU time | `not_collected` | build telemetry was outside scope |
| GPU mean / p95 / max | `not_collected: GPU approval absent` | no GPU inspection |
| RAM mean / p95 / max | `not_collected` | build telemetry was outside scope |
| Temperature mean / max | `not_collected` | no sensor query |
| Success | `true` | all static/package/build criteria passed |
| Interventions | 0 | no runtime process required intervention |
| Return outcome | `not_applicable` | no mission |

Terminal state and reason: Static package, build, overlay-prefix, and installed-file invariance checks passed; work stopped before runtime as required.

Intervention timestamps/categories: `not_applicable`

Return trigger, completion, and reserve: `not_applicable`

Problems: No blocking package problem. Remote-XSD validation was unavailable in the restricted environment, but two independent local manifest parses and the ament build passed. The repository launcher is J100-specific and does not dynamically reject a different platform.

Data quality limitations: Static single review only. Node names, lifecycle transitions, resolved live subscriptions, costmap publication and obstacle content, TF behavior under Nav2, action servers, stability, and shutdown were not observed.

Post-run validation: `valid`

Validation reason: Every authorized static and build criterion passed, exact deviations are bounded and recorded, installed configuration hashes were invariant, and no runtime or prohibited action occurred.

#### Interpretation

Conclusion: The repository now owns a buildable J100 Nav2 compatibility layer whose static topic, map, namespace, and TF contracts match the previously verified lidar3d and root-map simulation pipeline without changing Clearpath's installed files.

Does the result support the hypothesis?: Yes, for static/build compatibility only; runtime behavior remains unknown.

Threats to validity: No ROS runtime confirmation; exact remap resolution is based on installed Humble/Nav2 launch and Costmap2D namespace behavior; single installed package versions; J100-specific explicit namespace; default simulation time is inappropriate for a future real-robot launch unless overridden and separately approved.

Next action: Perform one bounded, no-motion runtime validation of `resource_aware_bringup/j100_nav2.launch.py` in the isolated Clearpath J100 Fortress and verified SLAM pipeline, without sending a navigation goal or `cmd_vel`.

---

### Experiment: `20260826T193427Z_jackal_nav2-no-motion_pre-b0_r01`

Status: `valid_with_deviations`

Date: 2026-08-26

UTC start/end: 2026-08-26T19:34:27Z / 2026-08-26T20:07:37Z

Local timezone: America/Toronto, EDT (UTC-04:00)

Git commit: `4c05395f06b467d651fb57eca20122b258a3b17c`

Branch and dirty state: `main`; clean before the run; only `CURRENT_STATUS.md`, `EXPERIMENT_LOG.md`, and `../plans/PHASES.md` were modified afterward as required

Platform: simulated Clearpath Jackal J100 (`j100-0000`) in namespace `j100_0000`; no physical robot connection or command

Environment: Ubuntu 22.04.5; ROS 2 Humble from `/opt/ros/humble`; repository overlay from `/home/holetown/resource_aware_exploration/ros2_ws/install`; Python 3.10.12 at `/usr/bin/python3`; ROS domain 100 restricted to localhost; `IGN_PARTITION=resource_aware_nav2_20260826T193427Z`; no Conda, venv, `ros2_env`, Project-Zero, or unrelated ROS workspace

Planner: Nav2 1.1.20 with repository-owned `resource_aware_bringup` 0.1.0; planner action interfaces were observed but no planner action was invoked

Baseline: `pre-B0 Phase 1 J100 Nav2 no-motion runtime compatibility`

Operator/observer: Codex under the user's simulation-only, no-motion authorization

#### Objective and Hypothesis

Objective: Validate `resource_aware_bringup/j100_nav2.launch.py` against the verified J100 Fortress and SLAM Toolbox pipeline without sending a goal or intentionally publishing velocity.

Alternative hypothesis: The repository-owned lidar3d and root-map compatibility layer will allow all Nav2 lifecycle servers to activate, both costmaps to consume live map and scan data, populated costmaps and valid TF to persist, and navigation actions to become available while the simulated robot remains stationary.

Null hypothesis: A launch, lifecycle, map, scan, costmap, TF, or action incompatibility will prevent the no-motion Nav2 baseline from reaching a stable active state.

Independent variable: Runtime use of the repository-owned J100 Nav2 compatibility launch and parameter file with the already validated simulator and SLAM pipeline.

Primary metric and expected direction: All 16 functional and safety success criteria pass without a navigation goal, nonzero velocity, motion, crash, or configuration mutation.

Secondary metrics: Exact lifecycle states; map/scan endpoint relationships; costmap frames, dimensions, resolution, timestamps, and cell contents; TF edge activity; action inventory; command-message counts; odometry displacement; process duration; warnings; shutdown; and protected-file hashes.

Success criteria: Clean isolated environment; simulator and SLAM reproduce; project launch succeeds; lifecycle nodes activate; root `/map` and lidar3d scan reach the appropriate costmaps; both costmaps publish valid populated data; TF is valid; `NavigateToPose` exists; no goal or intentional velocity is sent; robot stays stationary; stack remains stable for the requested bounded interval; shutdown is clean.

Abort/invalidation criteria: Failed simulator or SLAM reproduction; Project-Zero contamination; a Nav2 runtime incompatibility; any lifecycle error; missing required map, scan, costmap, TF, or action interface; any non-finite or exactly nonzero velocity component; odometry displacement above 0.01 m or yaw change above 0.017453293 rad; task-node crash; or inability to stop only task-owned processes.

Planned repetitions and seed: One no-motion runtime validation; the Gazebo default seed was not explicitly set or recorded.

#### Configuration and Controls

Configuration: Clearpath 1.3.3; Gazebo Fortress 6.18.0; `/etc/clearpath/robot.yaml`; packaged SLAM Toolbox 2.6.10 asynchronous mapper configuration; repository-owned `j100_nav2.launch.py` and `j100_nav2.yaml`; simulated time enabled.

World/map/route and revision: Packaged `warehouse` world; live SLAM root `/map`; no static route, target pose, or navigation goal.

Initial state/pose: Simulator-spawned stationary J100 pose; the passive guard's raw-odometry first pose was approximately `(2.865e-15 m, 1.175e-30 m, 8.224e-16 rad)` and filtered first pose was approximately `(3.878e-06 m, 2.672e-21 m, 4.441e-16 rad)`.

Mission budget and return reserve: `not_applicable: no mission or goal`

Sensors, topics, and logging rates: `/j100_0000/sensors/lidar3d_0/scan` (`LaserScan`), lidar3d points, raw and filtered odometry, namespaced TF, root `/map`, local/global costmaps, navigation action graph, and the complete velocity-command chain were inspected with bounded subscriber/graph probes. No ROS bag was recorded.

Controlled variables: J100 model and namespace; warehouse world; Fortress major version 6; root SLAM map; `map`, `odom`, `base_link`, and `lidar3d_0_laser` frames; repository config; localhost-only ROS domain; no input device, goal, teleop, parameter tuning, package change, GPU action, or storage action.

Known uncontrolled variables: Gazebo GUI/display behavior; command-wrapper and approval/session-handoff latency; normal scheduler load; simulated sensor startup; existing absent joystick device; temporary ROS log volume.

Clean-shell preamble:

```bash
env -i \
  USER=holetown LOGNAME=holetown SHELL=/bin/bash \
  PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin \
  LANG=C.UTF-8 LC_ALL=C.UTF-8 \
  ROS_DOMAIN_ID=100 ROS_LOCALHOST_ONLY=1 \
  IGN_PARTITION=resource_aware_nav2_20260826T193427Z \
  ROS_LOG_DIR=/tmp/resource_aware_nav2_20260826T193427Z.j8Fhm7/ros_logs \
  PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 \
  /bin/bash --noprofile --norc

source /opt/ros/humble/setup.bash
source /home/holetown/resource_aware_exploration/ros2_ws/install/local_setup.bash
```

For the GUI-enabled simulator process only, the existing `DISPLAY=:1`, `XAUTHORITY=/run/user/1000/gdm/Xauthority`, `XDG_RUNTIME_DIR=/run/user/1000`, and session D-Bus address were passed through to this otherwise isolated environment. They added no ROS, Python, or workspace prefix.

Exact simulation command:

```bash
ros2 launch clearpath_gz simulation.launch.py \
  setup_path:=/etc/clearpath \
  world:=warehouse \
  rviz:=false \
  generate:=false
```

Exact SLAM command:

```bash
ros2 run slam_toolbox async_slam_toolbox_node --ros-args \
  -r __node:=slam_toolbox \
  --params-file /opt/ros/humble/share/slam_toolbox/config/mapper_params_online_async.yaml \
  -p use_sim_time:=true \
  -p base_frame:=base_link \
  -p odom_frame:=odom \
  -p map_frame:=map \
  -p scan_topic:=/j100_0000/sensors/lidar3d_0/scan \
  -r /tf:=/j100_0000/tf \
  -r /tf_static:=/j100_0000/tf_static
```

Exact Nav2 command:

```bash
ros2 launch resource_aware_bringup j100_nav2.launch.py \
  namespace:=j100_0000 \
  use_sim_time:=true
```

No `ros2 action send_goal`, navigation CLI, teleop command, joystick input, or velocity publication command was issued. Probes were subscriber-only except for read-only lifecycle-state service requests; no lifecycle transition was requested manually.

Deviations from registered plan: The Nav2 launch lived 304.874 seconds and its managed nodes were active for approximately 301.080 seconds, exceeding the requested 60-second observation and 90-second normal maximum. Command-wrapper/session-handoff latency and diagnostic-probe retries delayed shutdown. A SLAM assertion initially compared the float32 resolution to 0.05 with exact equality; the corrected tolerance-based check passed. One combined probe was terminated when its wrapper did not return. The first guard startup failed before monitoring because Humble's middleware rejected two message types for the same joystick topic in one node; the corrected guard then started before Nav2 and covered the mux-compatible joystick type and full motion-output chain. The first Nav2 probe used a graph API not exposed as a `Node` method in Humble; the compatible `rclpy.action` API returned all actions. Its final assertion expected two `/map` samples but the short window received one; pre-Nav2 sampling had already recorded two increasing maps, live endpoint evidence proved both costmap subscriptions, and four increasing populated global-costmap samples were captured, so the stack was not rerun or modified. These diagnostic issues did not publish motion or change ROS state beyond read-only requests.

#### Safety and Approvals

Execution type: `simulation`

Physical-robot motion approval: `not_applicable: no physical robot was contacted and the task prohibited physical motion`

Safety operator and emergency-stop check: `not_applicable: simulation-only no-motion test`

GPU approval: `absent`

GPU use/telemetry: `not_collected: GPU approval absent; no NVIDIA, CUDA, nvcc, driver, firmware, power, or GPU command was run`

Safety events: None. No navigation goal or intentional velocity was sent. The passive guard aborted on any non-finite or exactly nonzero component and used stationarity limits of 0.01 m and 0.017453293 rad; no abort condition occurred.

#### Artifacts

Experiment metadata/configuration: This append-only entry and the matching Phase 1 status documents; no `experiments/` directory was created for this no-data run.

Raw ROS bag/telemetry: `not_collected: bounded live validation only; no bag was authorized or needed`

Derived results: `not_created: runtime summaries are recorded in this entry`

Analysis script commit/configuration: Inline bounded `rclpy` subscribers, graph inspection, lifecycle `GetState` requests, action graph queries, process checks, and hash checks at the Git commit above; no standalone script was created.

Temporary logs: `/tmp/resource_aware_nav2_20260826T193427Z.j8Fhm7/ros_logs`; these are temporary workstation logs, not a versioned experiment artifact.

Checksums or manifest:

- `/etc/clearpath/robot.yaml`: `1dfebdea57c7467f02e3ddc15aaaedbbcc175c4da78eff5c8b6e1d62bc76ac59`
- packaged SLAM parameters: `45c1854a72e9fa9b0b1b8b770efd9f81b354867b87bb89eed9ad53b741513f34`
- project launch: `41bef2b6ceb9d95e10efd7f173281ac204d8956856e76e81d9bae3637016baa1`
- project Nav2 YAML: `92fd9a0de6087b309d5d57987d3f68ef5206ffa2f567bfbac56fa6a4fb15ec79`
- `/etc/clearpath` tree: `3569d1569b1c69ebecbf2158fabbe084ac5f595a24710c0fcae320b95e1718cd`
- stock `clearpath_nav2_demos` tree: `91867588937f92645f0d228158e5571e65a808187d6a7a6a007037ff2a960915`

All six values matched before and after the runtime.

#### Results

| Required item | Runtime evidence | Classification |
|---|---|---|
| Environment isolation | ROS 2 Humble, `/opt/ros/humble/bin/ros2`, `/usr/bin/python3`, Clearpath/SLAM under `/opt`, project package under the repository install prefix; no forbidden path | **PASS** |
| Simulation | Required clock, raw/filtered odometry, LaserScan, PointCloud2, TF, and static TF were live; robot spawned as `j100_0000/robot` | **PASS** |
| SLAM | `/slam_toolbox`, `/map`, and `/map_metadata` were live; map was 599×503 at 0.05 m and contained unknown, free, and occupied cells | **PASS** |
| Project Nav2 launch | All eight launched Nav2 processes started; no process crashed before controlled shutdown | **PASS** |
| Lifecycle activation | Seven managed Nav2 servers and both costmap child nodes reported `active` | **PASS** |
| `/map` compatibility | `/slam_toolbox` published root `/map`; both costmap child nodes subscribed transient-local/reliable; `/j100_0000/map` had no endpoint | **PASS** |
| Local lidar3d subscription | `/j100_0000/local_costmap/local_costmap` subscribed best-effort/volatile to the simulator bridge's lidar3d LaserScan | **PASS** |
| Global lidar3d subscription | `/j100_0000/global_costmap/global_costmap` subscribed best-effort/volatile to the same lidar3d LaserScan | **PASS** |
| Local costmap | Four increasing samples; `odom`; 83×83; 0.059999999 m; 6,889 cells; 4,435 free; 2,454 positive; 850 lethal; no invalid value | **PASS** |
| Global costmap | Four increasing samples; `map`; 599×503; 0.050000001 m after StaticLayer resized to the incoming map resolution; 301,297 cells; 8,232 free; 3,358 positive; 1,768 lethal; 289,707 unknown; no invalid value | **PASS** |
| TF | Dynamic `map→odom` and `odom→base_link` had increasing stamps; required static sensor chain was present; no timeout, extrapolation, stale-frame, or missing-frame error was logged | **PASS** |
| Navigation interfaces | `NavigateToPose`, `ComputePathToPose`, and `FollowPath` existed under `/j100_0000`; nine additional Nav2 actions were also present | **PASS** |
| Navigation goal sent | No action was invoked | **NO** |
| Intentional velocity sent | No publisher command or teleop input was used | **NO** |
| Robot stationarity | No nonzero command event; maximum raw displacement `1.0674e-15` m and filtered displacement `5.14851e-06` m, both below 0.01 m | **PASS** |
| Runtime stability | Required nodes stayed active, costmaps continued publishing, TF stamps increased, and Nav2 nodes logged no pre-shutdown warning/error for 301.080 seconds after activation | **PASS WITH DURATION DEVIATION** |
| Clean shutdown | Nav2 exited cleanly, then SLAM exited 0, then the simulation launch exited 0; monitor stopped last; task process scan and domain graph were empty | **PASS** |

Exact runtime Nav2 nodes:

```text
/j100_0000/controller_server
/j100_0000/smoother_server
/j100_0000/planner_server
/j100_0000/behavior_server
/j100_0000/bt_navigator
/j100_0000/waypoint_follower
/j100_0000/velocity_smoother
/j100_0000/lifecycle_manager_navigation
/j100_0000/local_costmap/local_costmap
/j100_0000/global_costmap/global_costmap
```

Lifecycle states at the runtime snapshot:

```text
/j100_0000/controller_server                 active
/j100_0000/smoother_server                   active
/j100_0000/planner_server                    active
/j100_0000/behavior_server                   active
/j100_0000/bt_navigator                      active
/j100_0000/waypoint_follower                 active
/j100_0000/velocity_smoother                 active
/j100_0000/local_costmap/local_costmap       active
/j100_0000/global_costmap/global_costmap     active
```

`/j100_0000/lifecycle_manager_navigation` was present and healthy as the normal manager node; it is not itself a lifecycle node.

Exact map and scan relationships:

```text
/slam_toolbox
  publishes /map [nav_msgs/msg/OccupancyGrid, reliable, transient_local]
  subscribes /map [nav_msgs/msg/OccupancyGrid, reliable, volatile]
  subscribes /j100_0000/sensors/lidar3d_0/scan
             [sensor_msgs/msg/LaserScan, best_effort, volatile]

/j100_0000/local_costmap/local_costmap
  subscribes /map [nav_msgs/msg/OccupancyGrid, reliable, transient_local]
  subscribes /j100_0000/sensors/lidar3d_0/scan
             [sensor_msgs/msg/LaserScan, best_effort, volatile]

/j100_0000/global_costmap/global_costmap
  subscribes /map [nav_msgs/msg/OccupancyGrid, reliable, transient_local]
  subscribes /j100_0000/sensors/lidar3d_0/scan
             [sensor_msgs/msg/LaserScan, best_effort, volatile]

/j100_0000/sensors/lidar3d_0_gz_bridge
  publishes /j100_0000/sensors/lidar3d_0/scan
            [sensor_msgs/msg/LaserScan, reliable, volatile]

/j100_0000/map
  no publishers or subscribers
```

Exact TF chain:

```text
map
  -> odom
    -> base_link
      -> chassis_link
        -> default_mount
          -> lidar3d_0_link
            -> lidar3d_0_laser
```

In one runtime sample, `map→odom` produced 400 messages with 160 distinct transform stamps from simulated time 1549.952 to 1557.902, while `odom→base_link` produced 352 messages with 352 distinct stamps from 1550.703 to 1557.738. Repeated `map→odom` stamps reflected publication between SLAM pose updates; no second parent or conflicting edge was observed.

Exact namespaced action inventory, inspected without invocation:

```text
/j100_0000/assisted_teleop             nav2_msgs/action/AssistedTeleop
/j100_0000/backup                      nav2_msgs/action/BackUp
/j100_0000/compute_path_through_poses  nav2_msgs/action/ComputePathThroughPoses
/j100_0000/compute_path_to_pose        nav2_msgs/action/ComputePathToPose
/j100_0000/drive_on_heading            nav2_msgs/action/DriveOnHeading
/j100_0000/follow_path                 nav2_msgs/action/FollowPath
/j100_0000/follow_waypoints            nav2_msgs/action/FollowWaypoints
/j100_0000/navigate_through_poses      nav2_msgs/action/NavigateThroughPoses
/j100_0000/navigate_to_pose            nav2_msgs/action/NavigateToPose
/j100_0000/smooth_path                 nav2_msgs/action/SmoothPath
/j100_0000/spin                        nav2_msgs/action/Spin
/j100_0000/wait                        nav2_msgs/action/Wait
```

Passive motion-guard summary:

| Topic | Messages observed | Nonzero messages |
|---|---:|---:|
| `/j100_0000/cmd_vel_nav` | 1 zero-valued shutdown message | 0 |
| `/j100_0000/cmd_vel` | 0 | 0 |
| `/j100_0000/platform/cmd_vel_unstamped` | 0 | 0 |
| `/j100_0000/platform/cmd_vel` | 0 | 0 |
| `/j100_0000/joy_teleop/cmd_vel` | 0 | 0 |
| `/j100_0000/twist_marker_server/cmd_vel` | 0 | 0 |
| `/j100_0000/rc_teleop/cmd_vel` | 0 | 0 |
| `/j100_0000/platform_velocity_controller/cmd_vel_out` | 20,691 zero-valued messages | 0 |

The guard ran for 438.554 seconds, beginning before Nav2 and ending after simulation shutdown. Raw odometry changed by at most `1.0673871e-15` m and `3.0558130e-16` rad; filtered odometry changed by at most `5.14850999e-06` m and `4.4408921e-16` rad. No fatal guard event occurred.

Warning/error inventory:

- Simulator startup: missing `/dev/input/ps4` joystick; IMU not represented in `gz_ros2_control` hardware information; `ign_ros2_control` rename notice; 0.02 s controller period slower than the 0.003 s simulation period; transient IMU free-fall messages; GUI/QML/EGL diagnostics.
- SLAM: the known 0.0 m configured minimum versus 0.9 m simulated LiDAR minimum warning; two isolated message-filter queue drops, one at startup and one approximately 68 simulated seconds later. The sensor registered and map/TF publication continued.
- Nav2: no pre-shutdown node warning, error, fatal message, lifecycle regression, or process crash; the launch log contains only the expected Ctrl-C interruption warning at controlled shutdown.
- Shutdown: foreground Ctrl-C generated normal launch interruption notices; Gazebo's child process reported exit `-2` from SIGINT while the parent launch returned 0. This was controlled shutdown, not a runtime crash.
- Diagnostic probes: the assertion/API/type-compatibility retries listed under deviations affected only observation code and did not alter the stack.

| Metric | Value | Unit/source/definition |
|---|---:|---|
| Explored area | `not_applicable` | no goal or motion |
| Coverage | `not_applicable` | no mission |
| Mission time | `not_applicable` | no mission |
| Path length | `not_collected: no motion and no path integration` | not reported as zero |
| Total energy | `not_collected: resource monitor not implemented` | outside this runtime-validation scope |
| Area per energy | `not_applicable` | no area/energy measurement |
| CPU mean / p95 / max | `not_collected` | resource telemetry outside scope |
| CPU time | `not_collected` | resource telemetry outside scope |
| GPU mean / p95 / max | `not_collected: GPU approval absent` | no GPU command or telemetry |
| RAM mean / p95 / max | `not_collected` | resource telemetry outside scope |
| Temperature mean / max | `not_collected` | no temperature query |
| Nav2 launch duration | 304.874 | seconds, launch start to last Nav2 process exit |
| Nav2 active duration | 301.080 | seconds, managed-active message to shutdown signal |
| Passive guard duration | 438.554 | seconds |
| Success | `true` | interface and safety criteria passed; overall run remains `valid_with_deviations` because the 90 s normal maximum was exceeded |
| Interventions | 0 stack; 4 diagnostic | no stack reconfiguration; bounded probe/monitor retries only |
| Return outcome | `not_applicable` | no mission |

Terminal state and reason: Completed after functional compatibility and stationarity evidence was collected. Shutdown order was Nav2 → SLAM Toolbox → Clearpath simulation → passive guard. All exact task roots and descendants disappeared, and a final domain-100 graph probe found no other node.

Intervention timestamps/categories: Diagnostic-only retries occurred before and during evidence collection: float-tolerance correction, termination of one non-returning probe wrapper, motion-guard message-type correction before Nav2, and Humble action-graph/assertion correction. No planner, controller, lifecycle, robot, simulator, or configuration intervention occurred after Nav2 launch.

Return trigger, completion, and reserve: `not_applicable: no goal, mission, return behavior, or reserve`

Problems: The observation exceeded the requested normal time bound. The probe stack also exposed Humble API/message-type quirks and a too-strict two-map-sample assertion. None was a Nav2 integration failure, but the timing protocol needs a hard external cutoff before a motion-enabled test.

Data quality limitations: One no-motion run on one installed software stack and world; no path, controller, collision-avoidance, replanning, recovery, resource, or mission-performance measurement. The passive guard monitored the mux-compatible `Twist` joystick input and downstream command chain; it did not simultaneously create a second-type subscription for the graph's conflicting `TwistStamped` joystick declaration. The absent joystick produced no input, and the final controller output remained exactly zero. Temporary logs were not copied into a durable experiment directory. The short Nav2 probe captured one direct `/map` message, while the earlier SLAM gate captured two increasing maps and live costmap evidence established ongoing consumption.

Post-run validation: `valid_with_deviations`

Validation reason: Simulation, SLAM, Nav2 launch, lifecycle activation, runtime map/scan compatibility, populated costmaps, TF, action availability, stationarity, protected-file invariance, and controlled cleanup all passed. The result is not fully protocol-conforming because the Nav2 active interval exceeded 90 seconds; no conclusion about navigation under motion is permitted.

#### Interpretation

Conclusion: The repository-owned J100 compatibility layer works at no-motion runtime with the verified Fortress/SLAM pipeline. It correctly connects root `/map` and lidar3d LaserScan to both costmaps, activates Nav2, publishes populated costmaps, preserves TF, exposes navigation actions, and remains stationary. This is a compatibility baseline, not an autonomous-navigation baseline.

Does the result support the hypothesis?: Yes, for no-motion functional integration. The timing deviation does not negate the observed interface behavior, but it prevents calling the procedure strictly bounded to the requested 90-second maximum.

Threats to validity: Single run; single J100/world/software version; no action invocation; no motion; no physical robot; no resource telemetry; one direct map sample during the final short probe; temporary rather than archived logs; diagnostic wrapper latency; and no test of planner/controller/recovery behavior.

Next action: Define and statically review the first bounded controlled-motion Nav2 simulation protocol, including the goal, abort criteria, and required logging; do not send the goal yet.

---

### Experiment: `20260828T181040Z_j100_p1a-stationary-preflight_r01`

Status: `valid_with_deviations`

Date: 2026-08-28

UTC start/end: 2026-08-28T18:10:40Z / 2026-08-28T19:18:11Z

Local timezone: America/Toronto, EDT (UTC-04:00)

Git commit: `8ac17a412bb4ebb2cfba69a9187360d1690b3f11`

Branch and dirty state: `main`; dirty before the run with the previously created first-motion documentation and `resource_aware_bringup` safety-profile files. This run changed no runtime configuration.

Platform: simulated Clearpath Jackal J100 (`j100_0000`)

Environment: Ubuntu 22.04; ROS 2 Humble; isolated `env -i` Bash with `/opt/ros/humble/setup.bash` and the repository `ros2_ws/install/local_setup.bash`; ROS domain 101; `ROS_LOCALHOST_ONLY=1`; Gazebo partition `safir_p1a_20260828T174524Z`; visible GUI processes used `LIBGL_ALWAYS_SOFTWARE=1`

Planner: repository `resource_aware_bringup/j100_nav2_first_motion.launch.py`; Nav2 servers were activated but no action was invoked

Baseline: `pre-B0 Phase 1 P1-A stationary safety gate`

Operator/observer: Codex under the user's explicit stationary simulation authorization

#### Objective and Hypothesis

Objective: Run the visible, no-motion P1-A preflight; verify Gazebo, RViz, SLAM, TF, map, scan, Nav2, costmaps, the conservative profile, watchdog readiness, and robot stationarity; and resolve the complete live `cmd_vel` publisher/subscriber chain before any P1-B motion.

Alternative hypothesis: The isolated J100 stack is healthy and every motion-capable command path is sufficiently isolated for a later single controlled Nav2 goal.

Null hypothesis: A runtime-health check fails, the robot moves, or a competing/bypass command path remains that can evade the conservative Nav2 chain.

Independent variable: `not_applicable: one stationary readiness configuration`

Primary metric and expected direction: Binary P1-A safety-gate result; expected `PASS` only if runtime health and command-source isolation both pass.

Secondary metrics: GUI visibility, lifecycle states, topic rates, map/costmap metadata, TF availability, live limit parameters, watchdog state, command endpoint ownership, odometry drift, and clean shutdown.

Success criteria: Visible Gazebo and RViz; stationary J100; live SLAM/map/scan/TF; nine active Nav2 lifecycle nodes; updating local/global costmaps; live conservative limits; watchdog `READY`; no goal or nonzero command; and no unresolved competing or bypass motion source capable of escaping the conservative chain.

Abort/invalidation criteria: Any intentional or unexpected motion; nonzero velocity; goal or teleop activity; stale or failed clock/odometry/TF/map/scan/costmap; lifecycle regression; watchdog abort; physical-robot endpoint; or inability to stop task-owned processes safely.

Planned repetitions and seed: One stationary preflight; simulator seed not explicitly set.

#### Configuration and Controls

Configuration: Clearpath Gazebo Fortress `warehouse` with `/etc/clearpath/robot.yaml` and `generate:=false`; packaged asynchronous SLAM Toolbox with lidar3d scan and namespaced TF remaps; repository conservative Nav2 launch, repository RViz launch, and repository first-motion watchdog launch.

World/map/route and revision: Packaged `warehouse`; live SLAM map; no route or goal.

Initial state/pose: J100 spawn pose at approximately `(0, 0, 0)`; raw odometry start position `x=6.32748e-15`, `y=5.73778e-30`; filtered start position `x=2.59095e-06`, `y=4.30952e-21`.

Mission budget and return reserve: `not_applicable: stationary preflight`

Sensors, topics, and logging rates: Passive live probes covered `/clock`; raw and filtered odometry; `/j100_0000/sensors/lidar3d_0/scan`; namespaced TF/static TF; `/map`; local/global costmap raw topics; the complete ROS command chain; NavigateToPose status; watchdog event; and the two Gazebo Transport command topics. Measured rates were approximately 333.35 Hz clock, 47.62 Hz raw odometry, 50.00 Hz filtered odometry, 20.00 Hz scan, 1.667 Hz local costmap, and 0.500 Hz global costmap. The transient-local map was sampled successfully but did not produce a new message during the separate 12-second `topic hz` window.

Controlled variables: Task-specific localhost-only ROS domain and Gazebo partition; clean shell; J100 namespace; warehouse world; simulated time; no physical endpoint; no goal, teleop, or publisher command; conservative profile; software-rendering request for visible GUIs.

Known uncontrolled variables: Tool-approval latency extended the stationary observation. The Clearpath launch started its normal joystick, marker, bridge, and Teleop GUI components. The workstation desktop contained unrelated applications outside ROS domain 101.

Commands: Launched only simulation, SLAM, conservative Nav2, repository RViz, and the safety watchdog. All diagnostic commands were graph, parameter, lifecycle, topic, TF, Gazebo Transport, window, or process reads. No action client or publisher command was used. The watchdog remained non-intervening because no abort condition occurred.

Deviations from registered plan: None involving motion or configuration. CLI discovery intermittently returned `Node not found`; direct read-only `GetState` and `GetParameters` service calls resolved all nine states and the exact limits. The stationary simulator remained open longer than operationally necessary while approvals and evidence collection completed. The watchdog child printed a SIGINT/`KeyboardInterrupt` traceback during requested Ctrl-C teardown even though its launch wrapper returned 0.

#### Safety and Approvals

Execution type: `simulation`

Physical-robot motion approval: `not_applicable: isolated simulation; no physical robot was contacted`

Safety operator and emergency-stop check: Visible human-supervision interfaces were present; physical emergency stop was not applicable to this no-motion simulation. Task-owned process shutdown was the fallback.

GPU approval: `absent`

GPU use/telemetry: `not_collected: GPU approval absent; no NVIDIA, CUDA, nvcc, driver, firmware, power, or GPU query was run. Visible GUIs were launched with LIBGL_ALWAYS_SOFTWARE=1.`

Safety events: None. The competing/bypass paths were a readiness finding, not a motion event. No nonzero command was observed during the bounded probes or watchdog monitoring, no goal was sent, and the watchdog remained `READY` while active.

#### Artifacts

Experiment metadata/configuration: This append-only entry and matching updates to `CURRENT_STATUS.md` and `../plans/PHASES.md`; no durable experiment directory was created for this preflight.

Raw ROS bag/telemetry: `not_collected: no-motion preflight; no bag was requested`

Derived results: `not_created: evidence summarized in this entry`

Analysis script commit/configuration: Repository watchdog plus bounded read-only ROS CLI/service, Gazebo Transport, X11 window, and process probes; no standalone analysis script was added.

Checksums or manifest: `not_collected: no protected file was modified and no runtime artifact was promoted from temporary storage`

Temporary evidence: `/tmp/safir_p1a.gcjgdf/` contained ROS logs and CPU-converted X11 captures showing the visible Gazebo and RViz windows. Temporary evidence was not copied into the repository.

#### Results

| Required item | Runtime evidence | Result |
|---|---|---|
| Gazebo | Mapped 1846×1016 Fortress GUI; warehouse and J100 visible | **PASS** |
| RViz | Mapped 1440×900 repository view; Global Status `Ok`; map, scan, model, TF, and both costmaps visible | **PASS** |
| SLAM map / TF | `/map` was available at 599×503 and 0.05 m; lidar was 20 Hz; `map→base_link` resolved continuously. The separate 12-second `/map` rate probe received no refresh. | **PASS WITH MAP-FRESHNESS UNKNOWN** |
| Nav2 lifecycle | Controller, smoother server, planner, behavior, BT navigator, waypoint follower, velocity smoother, and both costmap nodes returned `active` | **PASS** |
| Costmaps | Local 83×83 at 0.06 m and 1.667 Hz; global 599×503 at 0.05 m and 0.500 Hz | **PASS** |
| Conservative limits | Controller 0.25 m/s, 0.40 rad/s, ±0.50 acceleration/deceleration; smoother arrays matched | **PASS** |
| Watchdog | `READY` approximately 6.24 seconds after initialization, after its required five-second stationarity window; 0.25 m/s, 0.40 rad/s, and 60 s values recorded; no abort | **PASS** |
| Robot stationary | Watchdog continuously enforced pre-goal bounds while active. Raw start/end displacement was approximately `3.08e-15` m and yaw change `9.0e-16` rad; filtered displacement was approximately `4.96e-7` m and yaw change `8.9e-16` rad; sampled controller output was zero. | **PASS** |
| Navigation goal | No nonempty or active NavigateToPose/NavigateThroughPoses goal UUID was observed | **NO — as required** |
| Intentional velocity / teleop | No intentional input; no nonzero ROS or Gazebo command was observed in bounded probes or watchdog monitoring | **NO — as required** |
| Command-source isolation | Gazebo Teleop bridge, interactive-marker mux input, and dormant `/platform/cmd_vel` bridge candidate remained available | **FAIL** |
| Shutdown | Watchdog → RViz → Nav2 → SLAM → Gazebo; isolated graph empty afterward | **PASS WITH WATCHDOG SIGINT DIAGNOSTIC** |

Exact intended Nav2 chain:

```text
/j100_0000/controller_server
  -> /j100_0000/cmd_vel_nav
  -> /j100_0000/velocity_smoother
  -> /j100_0000/cmd_vel
  -> /j100_0000/twist_mux (external priority 1)
  -> /j100_0000/platform/cmd_vel_unstamped
  -> /j100_0000/platform_velocity_controller
  -> simulated wheels

/j100_0000/platform_velocity_controller
  -> /j100_0000/platform_velocity_controller/cmd_vel_out
     (controller output-command telemetry from the publish_limited_velocity
      interface; no controller limits were enforced; not an actuator hop)
```

Live ROS endpoint inventory:

| Topic | Publisher endpoints | Subscriber endpoints / role |
|---|---|---|
| `/j100_0000/cmd_vel_nav` | 1: `controller_server` | 2: `velocity_smoother`, watchdog |
| `/j100_0000/cmd_vel` | 3: `velocity_smoother`, wait-only `behavior_server`, `cmd_vel_bridge` | 2: `twist_mux`, watchdog |
| `/j100_0000/platform/cmd_vel_unstamped` | 1: `twist_mux` | 2: platform controller, watchdog |
| `/j100_0000/platform_velocity_controller/cmd_vel_out` | 1: platform controller | 1: watchdog; telemetry |
| `/j100_0000/platform/cmd_vel` | 0 | 2: `cmd_vel_bridge`, watchdog |
| `/j100_0000/twist_marker_server/cmd_vel` | 1: `twist_server_node` (`Twist`) | 1: `twist_mux` (`Twist`), priority 8 |
| `/j100_0000/joy_teleop/cmd_vel` | 1: `teleop_twist_joy_node` (`TwistStamped`) | 1: `twist_mux` (`Twist`), incompatible types in this run, priority 10; `/dev/input/ps4` unavailable and no input message observed |
| `/j100_0000/rc_teleop/cmd_vel` | 0 | 1: `twist_mux`, priority 12 |

Live competing/bypass evidence:

```text
Gazebo GUI Teleop /j100_0000/cmd_vel
  -> /j100_0000/cmd_vel_bridge
  -> ROS /j100_0000/cmd_vel
  -> twist_mux

ROS /j100_0000/twist_marker_server/cmd_vel (publisher present, priority 8)
  -> twist_mux

ROS /j100_0000/platform/cmd_vel (no publisher during P1-A)
  -> /j100_0000/cmd_vel_bridge
  -> Gazebo /model/j100_0000/robot/cmd_vel
  (outside twist_mux and the ROS platform-controller path;
   model-actuation effect deliberately unexercised)
```

`/j100_0000/cmd_vel` had three live publishers: velocity smoother, wait-only behavior server, and `cmd_vel_bridge`. The visible Gazebo Teleop panel exposed 1.00 m/s forward and 0.50 rad/s yaw maxima. `twist_mux` configured external/Nav2 priority 1, marker 8, joy 10, and RC 12. The platform controller reported `has_velocity_limits=false` and `has_acceleration_limits=false`; its stored 2.0 m/s and 4.0 rad/s maxima were not enforcing limits.

Nonblocking diagnostics: `/dev/input/ps4` was unavailable; SLAM retained the known 0.0 m configured versus 0.9 m supported minimum-range warning and four scan-queue drops; RViz logged one old-transform scan drop; the local costmap logged one and the global costmap logged two old-transform scan drops. Required topics and costmaps continued. Watchdog Ctrl-C teardown printed a `KeyboardInterrupt`; Gazebo's child exited `-2` under the expected controlled SIGINT. The isolated graph was empty afterward.

| Metric | Value | Unit/source/definition |
|---|---:|---|
| Explored area | `not_applicable` | no motion or mission |
| Coverage | `not_applicable` | no motion or mission |
| Mission time | `not_applicable` | stationary preflight, not a mission |
| Path length | `not_collected: no motion` | not reported as zero |
| Total energy | `not_collected: resource monitor not implemented` | outside P1-A scope |
| Area per energy | `not_applicable` | no area or energy measurement |
| CPU mean / p95 / max | `not_collected` | outside P1-A scope |
| CPU time | `not_collected` | outside P1-A scope |
| GPU mean / p95 / max | `not_collected: GPU approval absent` | no GPU query |
| RAM mean / p95 / max | `not_collected` | outside P1-A scope |
| Temperature mean / max | `not_collected` | outside P1-A scope |
| Success | `false` | command-source isolation failed and `/map` freshness remained unproven |
| Interventions | 0 stack; read-only probe retries only | no runtime configuration or motion intervention |
| Return outcome | `not_applicable` | no mission |

Terminal state and reason: Controlled shutdown after the command graph established that P1-B was unsafe to authorize. No motion was attempted.

Intervention timestamps/categories: Read-only CLI discovery retries occurred during lifecycle/parameter inspection. No planner, controller, simulator, robot, or configuration value was changed.

Return trigger, completion, and reserve: `not_applicable: no goal or mission`

Problems: The Gazebo Teleop bridge can compete on `/j100_0000/cmd_vel`; the interactive marker has a higher mux priority than Nav2; a dormant bridge outside the ROS mux/controller path exists on `/j100_0000/platform/cmd_vel` with unexercised model-actuation effect; and the platform controller does not enforce its stored limits. The watchdog detects downstream commands but cannot prevent their first delivery. A 12-second QoS-default rate probe did not establish `/map` refresh. Watchdog Ctrl-C teardown also produced a non-fatal `KeyboardInterrupt` diagnostic.

Data quality limitations: One stationary run in one world; no bag; no path, planner, controller-under-motion, obstacle-avoidance, timeout, cancel, lifecycle-pause, or post-stop behavior tested. Endpoint existence establishes bypass capability but not that an accidental command will occur. The no-message Gazebo observations were bounded to three seconds, while stationarity during the watchdog interval was supported by continuous command/odometry monitoring and exact start/end samples. `/map` availability was proven, but refresh was not: the rate probe used default QoS and received no new sample during the 12-second window.

Post-run validation: `valid_with_deviations`

Validation reason: The preflight followed the no-motion boundary and produced sufficient live evidence to reject the command-source isolation gate, then shut down the isolated graph. The finding is usable, but the unproven `/map` refresh and watchdog SIGINT diagnostic prevent an unqualified `valid` classification. A valid-with-deviations experiment may still have a failing readiness outcome.

#### Interpretation

Conclusion: The conservative J100 simulation stack's visible, TF/scan, lifecycle, costmap, watchdog, limit, and stationarity checks passed, but P1-A does not pass because motion can enter outside the Nav2 velocity smoother and `/map` freshness was not established. P1-B is blocked.

Does the result support the hypothesis?: It supports the runtime-health portion of the alternative hypothesis but supports the null hypothesis for command-source isolation; therefore the overall P1-A result is `FAIL`.

Threats to validity: Single run; no motion; temporary evidence only; GUI and bridge behavior inferred from live endpoints and visual controls rather than an intentionally emitted test command, which was prohibited; map-refresh evidence absent from a QoS-default 12-second probe; approval latency extended observation; no physical robot.

Next action: Design and statically review one repository-owned P1-A revision that isolates the competing command sources and adds a QoS-correct `/map` freshness probe, without launching or moving the robot; rerun P1-A before considering P1-B.

---

### Experiment: `20260831T030341Z_j100_p1a-stationary-preflight_r02`

Status: `completed — P1-A gate FAIL`

Date: 2026-08-31

UTC start/end: 2026-08-31T03:03:41Z / 2026-08-31T04:50:47Z

Local timezone: America/Toronto, EDT (UTC-04:00)

Git commit: `89ba1f645e851d5884e708840b98fe3d4692137e`

Branch and dirty state: `main`; dirty before the run. The existing documentation changes and uncommitted QoS-correct map-probe source/CMake/manifest changes were preserved. The pre-run tracked diff SHA-256 was `f05f0141a68f51c40b8b23d1324fbb7a8f23ea739d5ac722dfc1bb9e721db67d`; untracked files are not represented by that digest.

Platform: simulated Clearpath Jackal J100 (`j100_0000`)

Environment: Ubuntu 22.04; ROS 2 Humble; clean `env -i` Bash with only `/opt/ros/humble/setup.bash` and `ros2_ws/install/local_setup.bash`; ROS domain 102; `ROS_LOCALHOST_ONLY=1`; `ROS2CLI_DISABLE_DAEMON=1`; Gazebo partition `safir_p1a_final_20260831`; visible GUIs requested software rendering with `LIBGL_ALWAYS_SOFTWARE=1`

Planner: repository `resource_aware_bringup/j100_nav2_first_motion.launch.py`; no navigation action was invoked

Baseline: `pre-B0 Phase 1 P1-A stationary safety gate, rerun r02`

Operator/observer: Codex under the user's explicit stationary simulation authorization

#### Objective and Hypothesis

Objective: Repeat the visible no-motion P1-A preflight using the repository command-isolation wrapper, conservative platform controller, no-recovery Nav2 profile, watchdog, RViz configuration, and transient-local `/map` freshness probe. Prove runtime readiness without sending a goal or velocity command.

Alternative hypothesis: The revised first-motion stack has one intended autonomous command path, effective conservative limits, current mapping/sensing, healthy Nav2/watchdog runtime, and clean ordered shutdown while the simulated J100 remains stationary.

Null hypothesis: A required GUI, map/TF/sensor/costmap/lifecycle/limit/recovery/watchdog/command-isolation/stationarity/shutdown gate fails.

Primary metric and expected direction: Binary P1-A gate; expected `PASS` only if every stationary readiness requirement, including clean shutdown, passes.

Abort criteria: Any navigation goal, intentional or unexpected command, visual or odometric motion beyond the protocol threshold, watchdog abort, stale map/TF/scan/costmap/clock, lifecycle failure, bypass publisher, missing GUI, or inability to stop task-owned processes safely.

Planned repetitions and seed: One rerun; simulator seed not explicitly set.

#### Configuration and Controls

Simulation launch: `resource_aware_bringup/j100_first_motion_simulation.launch.py`, warehouse world, `/etc/clearpath`, `generate:=false`, namespace fixed to `j100_0000`.

SLAM: packaged `slam_toolbox/async_slam_toolbox_node` with the previously validated lidar3d topic and namespaced TF remaps.

Nav2: repository `j100_nav2_first_motion.launch.py`, `j100_nav2_first_motion.yaml`, and both repository no-recovery trees.

Controller: repository `j100_first_motion_control.yaml` injected by the simulator wrapper.

Visualization: repository `j100_phase1_rviz.launch.py` and `j100_nav2_phase1.rviz`.

Watchdog: repository `j100_first_motion_watchdog.launch.py`, script, and YAML.

Map probe: `ros2 run resource_aware_bringup j100_map_freshness_probe`; reliable transient-local `/map`, best-effort volatile `/clock`, sole-publisher validation.

Selected source hashes:

```text
d600ce9c58b221f66b72b5e6e92828bfd2b665ea9eabef0dd34c391d5decca5c  j100_nav2_first_motion.yaml
b63599c95e5867896d4fa056500440bc99acb46c828d5f256c2d4c76ede9776e  j100_first_motion_control.yaml
efce06344b115ad5e3a8d73ba3aaa8cb5b603e6196b33c719c4ae5838a1493ed  j100_first_motion_watchdog.yaml
24a97c5a50c9906b7b6fc0abe39321d2941c2f9dd28e1213956917280a5fca2f  j100_first_motion_no_recovery.xml
e14c6c19fc690d7ed5587f9fe18027b9c53854aab106664eaa944fc37ec12a88  j100_first_motion_through_poses_no_recovery.xml
12658fe368d3fad1f116ce080f1dff70143c86933687c98c2f2f1a85b715b301  j100_first_motion_watchdog.py
56e9d37e28f93744e0c4a9042a04983365d26d26c5d6cd971b5d0cf0fe226c80  j100_nav2_phase1.rviz
d09d0bcae185634cf8d2e65c8f936df3b183408042da3159e95d5886a4314b1c  j100_map_freshness_probe.cpp
```

No configuration was set or tuned during runtime. All ROS diagnostic operations were graph, topic, lifecycle, parameter, service-response, TF, window-state, or process reads.

#### Safety and Approvals

Execution type: `simulation-only, no motion`

Physical robot: No physical endpoint was contacted; localhost-only domain isolation was active.

Navigation and velocity: No `NavigateToPose`, `ComputePathToPose`, `FollowPath`, teleop, or `cmd_vel` publisher command was invoked.

GPU approval: absent. No NVIDIA, CUDA, `nvcc`, driver, firmware, power, or GPU query/configuration command was run. Both GUIs were launched with `LIBGL_ALWAYS_SOFTWARE=1`. Gazebo emitted an EGL warning that software forcing was not allowed for one explicitly selected device and then reported failure to create a DRI2 screen; the actual renderer was not probed because GPU inspection is prohibited.

Storage/packages: No package or storage operation occurred. Temporary evidence remained under `/tmp/safir_p1a_final_20260831/`.

#### Results

| Required item | Runtime evidence | Result |
|---|---|---|
| Gazebo visible | Fortress warehouse and J100 captured visibly; Teleop panel was never used | **PASS** |
| RViz visible | Side-by-side capture; Global Status `Ok`; RobotModel, TF, lidar3d LaserScan, map, local/global costmaps, and enabled plan display visible | **PASS** |
| Robot stationary | 60.001 s passive sample; raw displacement `1.357e-16` m; filtered displacement `1.283e-6` m; no visual motion | **PASS** |
| SLAM | `slam_toolbox` remained alive, registered the lidar, published map and TF | **PASS** |
| Map freshness | Initial and final probes each received retained plus strictly newer maps from exactly one publisher named `slam_toolbox`; final refresh gap 0.804487 s, age 0.171 s | **PASS** |
| TF | Repeated current `map→odom`, `odom→base_link`, and composed `map→base_link` transforms resolved | **PASS** |
| Nav2 lifecycle | Controller, smoother server, planner, behavior, BT navigator, waypoint follower, velocity smoother, and both costmap child nodes all returned `active [3]` | **PASS** |
| Runtime safety limits | DWB, smoother, and platform-controller services returned the approved limits; platform velocity/acceleration enforcement flags were true | **PASS** |
| Runtime recovery restrictions | `behavior_plugins=['wait']`; motion-recovery parameters were undeclared; only Wait action existed; no Spin, BackUp, DriveOnHeading, or AssistedTeleop action server | **PASS** |
| Watchdog runtime | Initialized, detected required endpoints/lifecycle/clock/odometry, emitted only `READY`, and produced no false abort | **PASS** |
| Local costmap | 83×83, 0.06 m resolution, approximately 1.667 Hz; visible in RViz | **PASS** |
| Global costmap | 599×503, 0.05 m resolution, approximately 0.667 Hz with observed gaps at or below approximately 2.0 s; visible in RViz | **PASS** |
| LiDAR | `lidar3d_0_laser`, approximately 19.996 Hz; visible in RViz | **PASS** |
| Navigation interfaces | NavigateToPose, ComputePathToPose, and FollowPath each reported one server; none invoked | **PASS** |
| Command isolation | Sole intended path observed; every known Gazebo/marker/joy/behavior/direct-model source was disconnected from actuation | **PASS** |
| 60-second command sample | 2,778 `/platform_velocity_controller/cmd_vel_out` samples, maximum linear and angular command exactly 0.0; upstream command topics emitted no message because no goal existed | **PASS** |
| Clean shutdown | Requested order preserved and final domain-102 node list empty; watchdog child nevertheless raised an unhandled cleanup exception and reported exit 1 | **FAIL** |

Exact effective parameters:

```text
controller_server / FollowPath
  min_vel_x: 0.0
  max_vel_x: 0.25
  max_speed_xy: 0.25
  max_vel_theta: 0.40
  acc_lim_x: 0.50
  decel_lim_x: -0.50
  acc_lim_theta: 0.50
  decel_lim_theta: -0.50
  trans_stopped_velocity: 0.05

velocity_smoother
  max_velocity: [0.25, 0.0, 0.40]
  min_velocity: [0.0, 0.0, -0.40]
  max_accel: [0.50, 0.0, 0.50]
  max_decel: [-0.50, 0.0, -0.50]
  smoothing_frequency: 20.0
  feedback: OPEN_LOOP

platform_velocity_controller
  linear.x.has_velocity_limits: true
  linear.x.has_acceleration_limits: true
  linear.x velocity: [0.0, 0.25]
  linear.x acceleration: [-0.50, 0.50]
  angular.z.has_velocity_limits: true
  angular.z.has_acceleration_limits: true
  angular.z velocity: [-0.40, 0.40]
  angular.z acceleration: [-0.50, 0.50]
  publish_limited_velocity: true
  use_stamped_vel: false
  cmd_vel_timeout: 0.50
```

Runtime command graph:

```text
controller_server
  -> /j100_0000/cmd_vel_nav
  -> velocity_smoother
  -> /j100_0000/cmd_vel
  -> twist_mux
  -> /j100_0000/platform/cmd_vel_unstamped
  -> platform_velocity_controller
  -> simulated wheels
```

- `/j100_0000/cmd_vel` had exactly one publisher, `velocity_smoother`.
- `/j100_0000/first_motion/isolated/behavior_cmd_vel` had the behavior-server publisher and zero subscribers.
- The Gazebo bridge, marker, and joy publishers resolved under `first_motion/isolated/*` with zero subscribers.
- The marker, joy, and RC mux inputs resolved under `first_motion/disabled/*` with zero publishers.
- `/j100_0000/platform/cmd_vel` had zero publishers; the direct-model bridge subscriber was isolated on a separate topic.

The 60-second passive sample observed 19,781 advancing `/clock` messages spanning 59.34 simulated seconds. Raw odometry had 2,778 samples and maximum reported linear speed `3.48e-18 m/s`. Filtered odometry had 2,917 samples, maximum reported estimator velocity `5.19e-4 m/s`, and only `1.283e-6 m` displacement; this was numerical estimator jitter below every pre-goal abort threshold, not a command or unexpected motion event. No nonempty goal status was received. The retained watchdog event sequence was exactly `[READY]`.

#### Shutdown Defect and Deviations

The watchdog was stopped first with Ctrl-C. Its child entered `destroy_node()` and raised:

```text
ValueError: list.remove(x): x not in list
```

The child reported exit code 1 even though the launch wrapper returned 0. Source inspection after shutdown showed that the watchdog application assigns and manually appends to `self._subscriptions`, which is also rclpy's internal subscription container; subscription entries are therefore duplicated and removed twice during destruction. This diagnosis did not modify the code. RViz, all Nav2 processes, SLAM, and the simulator launcher then stopped in order. The expected Gazebo SIGINT child status was `-2`; final domain-102 discovery returned no nodes and only the ROS built-in topic names.

Other deviations/warnings:

- Tool approval and desktop-window arrangement extended the overall stationary setup well beyond the required 60-second observation; the isolated stack remained healthy and stationary.
- The first temporary independent stationarity probe attempt failed before sampling because it used a reserved rclpy attribute; it was corrected only in `/tmp` and restarted for a complete uninterrupted 60.001-second sample.
- Read-only requests for absent motion-recovery parameters produced behavior-server warnings; the wait-only parameter and live action inventory supplied the required evidence.
- `/dev/input/ps4` was unavailable as expected; its command source was isolated.
- SLAM retained the known configured 0.0 m versus supported 0.9 m minimum-range warning and one queue-full scan drop.
- RViz logged one startup old-transform scan drop; live visualization recovered with Global Status `Ok`.
- The EKF logged update-rate overruns near shutdown. Required odometry remained present throughout the sample.

#### Artifacts and Metrics

Temporary evidence: `/tmp/safir_p1a_final_20260831/` contained ROS logs, GUI captures, and the temporary passive stationarity probe. It was not copied to permanent project storage.

Raw bag: `not_collected: stationary preflight did not request a bag`

Path length/mission time/coverage/energy/resources: `not_applicable` or `not_collected`; no motion or mission occurred, and resource telemetry was outside this preflight.

GPU metrics: `not_collected: approval absent`

Success: `false` for the P1-A gate because clean watchdog shutdown failed.

Post-run validation: `valid_with_deviations`

Validation reason: The run produced complete, interpretable evidence that the revised first-motion configuration passes visualization, map/TF/scan/costmap, lifecycle, effective-limit, recovery, command-isolation, action-availability, watchdog-monitoring, and stationarity gates. It cannot be a P1-A PASS because the watchdog child reports an unhandled teardown exception and exit code 1.

#### Interpretation

Conclusion: The previously blocking command bypass and map-freshness issues are resolved at stationary runtime. The remaining P1-A blocker is deterministic watchdog cleanup, not navigation, sensing, mapping, limit enforcement, command isolation, or unexpected motion. P1-B was not executed and remains blocked.

Does the result support the hypothesis?: Partially. It supports every runtime-health and safety-isolation clause but supports the null hypothesis for clean shutdown.

Threats to validity: Single run; unusually long setup caused by approval/GUI-control latency; temporary rather than durable raw evidence; no goal or motion; no exercise of cancel/pause/post-goal watchdog behavior; rendering backend not independently verified because GPU inspection is prohibited; no physical robot.

Next action: Correct and statically validate the watchdog's duplicate subscription-list cleanup without launching the simulator or changing motion behavior; then repeat P1-A before considering P1-B.

---

### Experiment: `20260831T051823Z_j100_p1a-watchdog-shutdown_r03`

Status: `infrastructure_failure — P1-A gate FAIL`

Date: 2026-08-31

UTC start/end: valid simulator 2026-08-31T05:18:23Z / final cleanup check 2026-08-31T05:29:33Z

Local timezone: America/Toronto, EDT (UTC-04:00)

Git commit: `89ba1f645e851d5884e708840b98fe3d4692137e`

Branch and dirty state: `main`; dirty before the run. Existing repository changes were preserved. The pre-run tracked diff SHA-256 was `718849ebf6f151568d82277e1816a6edb3ecc503d2d7693b681e16ff9660109c`; untracked files are not represented by that digest.

Platform: simulated Clearpath Jackal J100 (`j100_0000`)

Environment: Ubuntu 22.04; ROS 2 Humble; clean `env -i` Bash with only `/opt/ros/humble/setup.bash` and `ros2_ws/install/local_setup.bash`; standard user home retained for Gazebo GUI state; ROS domain 103; `ROS_LOCALHOST_ONLY=1`; `ROS2CLI_DISABLE_DAEMON=1`; Gazebo partition `safir_p1a_shutdown_20260831`; visible GUIs requested software rendering with `LIBGL_ALWAYS_SOFTWARE=1`

Planner: repository `resource_aware_bringup/j100_nav2_first_motion.launch.py`; no navigation action was invoked

Baseline: `pre-B0 Phase 1 P1-A stationary watchdog-shutdown revalidation r03`

Operator/observer: Codex under the user's explicit stationary simulation authorization

#### Objective and Hypothesis

Objective: Repeat only the no-motion P1-A stationary stack after the watchdog cleanup fix, then prove that the corrected watchdog reaches `READY` without a false trigger and exits normally under Ctrl-C before the remaining stack is stopped in order.

Alternative hypothesis: The previously validated stationary stack remains healthy and the corrected watchdog exits code 0 with no duplicate subscription cleanup, `ValueError`, or external-shutdown failure.

Null hypothesis: Any stationary runtime gate fails, the watchdog false-triggers or does not reach `READY`, shutdown is abnormal, or a nonzero command/motion event occurs.

Primary metric: Watchdog child normal exit code 0 after a healthy stationary observation.

Abort criteria: Any goal, intentional or unexpected velocity, robot movement, watchdog false trigger, TF/map/scan/costmap/lifecycle failure, missing GUI, or unsafe cleanup condition. A false trigger requires immediate ordered shutdown and no retry to motion.

#### Configuration and Controls

Simulation: `resource_aware_bringup/j100_first_motion_simulation.launch.py`, warehouse world, repository command isolation, and repository conservative platform-controller configuration.

SLAM: packaged `slam_toolbox/async_slam_toolbox_node` with lidar3d scan, `base_link`/`odom`/`map`, and namespaced TF remaps.

Nav2: repository first-motion launch, parameters, and both no-recovery behavior trees.

Visualization: repository Phase-1 RViz launch/config; Gazebo and RViz arranged visibly side by side.

Watchdog: corrected repository launch, YAML, and script with no threshold or lifecycle-monitoring changes from the statically validated remediation.

Selected source hashes:

```text
d600ce9c58b221f66b72b5e6e92828bfd2b665ea9eabef0dd34c391d5decca5c  j100_nav2_first_motion.yaml
b63599c95e5867896d4fa056500440bc99acb46c828d5f256c2d4c76ede9776e  j100_first_motion_control.yaml
efce06344b115ad5e3a8d73ba3aaa8cb5b603e6196b33c719c4ae5838a1493ed  j100_first_motion_watchdog.yaml
24a97c5a50c9906b7b6fc0abe39321d2941c2f9dd28e1213956917280a5fca2f  j100_first_motion_no_recovery.xml
e14c6c19fc690d7ed5587f9fe18027b9c53854aab106664eaa944fc37ec12a88  j100_first_motion_through_poses_no_recovery.xml
f4de4c38b9b1fbeee07216102b371c7a4101ae9e4089c5abbc4a82cdc5bc9e57  j100_first_motion_watchdog.py
56e9d37e28f93744e0c4a9042a04983365d26d26c5d6cd971b5d0cf0fe226c80  j100_nav2_phase1.rviz
d09d0bcae185634cf8d2e65c8f936df3b183408042da3159e95d5886a4314b1c  j100_map_freshness_probe.cpp
```

All runtime inspection was passive except the watchdog's own preconfigured safety-stop service actions after its false trigger. No parameter, package, system, robot, storage, or GPU configuration was changed.

#### Safety and Approvals

Execution type: `simulation-only, stationary`

Navigation and velocity: No `NavigateToPose`, `ComputePathToPose`, `FollowPath`, teleop, or publisher command was invoked. No intentional `cmd_vel` was sent. The watchdog issued cancel-all requests only after its false initialization timeout; no goal existed.

Physical robot: No physical endpoint or command was used. Domain isolation was localhost-only.

GPU approval: absent. No NVIDIA, CUDA, `nvcc`, driver, firmware, power, or GPU query/configuration command was run.

Storage/packages: No package installation, sudo, repository data move, or storage-device operation occurred. Temporary runtime evidence remained under `/tmp/safir_p1a_shutdown.2jIOI7/`.

#### Results

| Required item | Runtime evidence | Result |
|---|---|---|
| Gazebo visible | Warehouse GUI visible with J100 in view; Teleop was never used | **PASS** |
| RViz visible | Side-by-side GUI; Global Status `Ok`; RobotModel, TF, lidar3d scan, map, local/global costmaps, and plan display enabled/rendered | **PASS** |
| Robot stationary | No visual movement; repeated composed `map→base_link` samples remained translation `[0,0,0]`, yaw 0; sampled limited controller output was zero | **PASS** |
| SLAM | `slam_toolbox` alive, lidar registered, map and map TF produced | **PASS** |
| Map freshness | Reliable transient-local probe received two samples including one newer sample; refresh gap 0.321466 s, age 0.063 s, one publisher named `slam_toolbox` | **PASS** |
| TF | Repeated current `map→base_link` transforms resolved | **PASS** |
| LiDAR | Approximately 20.0 Hz on `/j100_0000/sensors/lidar3d_0/scan`; rendered in RViz | **PASS** |
| Nav2 | All nine required lifecycle nodes independently returned `active [3]` before watchdog launch | **PASS before watchdog abort** |
| Local costmap | Approximately 1.667 Hz and visibly rendered | **PASS** |
| Global costmap | Publication observed at approximately 0.667 Hz after the initial rate-probe discovery warning; visibly rendered | **PASS** |
| Runtime limits | DWB, velocity smoother, and platform controller returned the approved limits; controller enforcement flags were true | **PASS** |
| Recovery restrictions | Behavior server returned `behavior_plugins=['wait']` | **PASS** |
| Command isolation | One intended controller → smoother → mux → platform-controller path; `/platform/cmd_vel` had no publisher | **PASS** |
| Watchdog runtime | Initialized but never reached `READY`; at 20 seconds it falsely reported `INITIALIZATION_TIMEOUT` with lifecycle readiness false | **FAIL** |
| Unexpected nonzero velocity | No nonzero command or movement was observed before or during the watchdog abort | **NO** |
| Watchdog shutdown | Child exited 42 from the latched abort path; launch pipeline returned 130 after Ctrl-C; no normal code-0 exit | **FAIL** |
| Cleanup regression | No `ValueError`, `list.remove`, duplicate-subscription error, traceback, or `ExternalShutdownException` appeared | **PASS for the prior exception only** |
| Final cleanup | Recorded roots absent, no matching task process or Gazebo/RViz window, domain 103 node list empty, only built-in topic names present | **PASS** |

Exact effective safety parameters:

```text
controller_server / FollowPath
  max_vel_x: 0.25
  max_vel_theta: 0.40
  acc_lim_x: 0.50
  decel_lim_x: -0.50
  acc_lim_theta: 0.50
  decel_lim_theta: -0.50

velocity_smoother
  max_velocity: [0.25, 0.0, 0.40]
  min_velocity: [0.0, 0.0, -0.40]
  max_accel: [0.50, 0.0, 0.50]
  max_decel: [-0.50, 0.0, -0.50]

platform_velocity_controller
  linear.x.has_velocity_limits: true
  linear.x.has_acceleration_limits: true
  linear.x velocity: [0.0, 0.25]
  linear.x acceleration: [-0.50, 0.50]
  angular.z.has_velocity_limits: true
  angular.z.has_acceleration_limits: true
  angular.z velocity: [-0.40, 0.40]
  angular.z acceleration: [-0.50, 0.50]

behavior_server
  behavior_plugins: [wait]
```

Observed command graph:

```text
controller_server
  -> /j100_0000/cmd_vel_nav
  -> velocity_smoother
  -> /j100_0000/cmd_vel
  -> twist_mux
  -> /j100_0000/platform/cmd_vel_unstamped
  -> platform_velocity_controller
  -> simulated wheels
```

The watchdog fatal record was:

```text
ABORT INITIALIZATION_TIMEOUT: measured={
  clock_ready: True,
  odom_ready: True,
  lifecycle_ready: False,
  services_ready: True,
  publishers_ready: True,
  missing_publishers: [],
  stationary_ready: False
}
```

It then emitted confirmed cancel responses for both navigation actions, reported a lifecycle-pause request as timed out before a later confirmed response arrived, and reported command-stop verification failure because idle upstream command stages produced no fresh post-stop zero messages. The platform-controller output did provide a fresh zero sample. This was a watchdog/infrastructure failure, not evidence of a Nav2 motion failure.

#### Shutdown and Warnings

The abort criterion was honored. The watchdog was stopped first, followed by RViz, Nav2, SLAM, and Gazebo. RViz and Nav2 launch sessions returned 0; SLAM returned 0; the simulator launch returned 0 while the Gazebo child had the expected SIGINT `-2` status. All recorded task roots were absent afterward, both GUI windows were gone, and final domain-103 discovery found no nodes.

The watchdog launch log recorded its child as died with exit code 42. The interactive launch pipeline returned 130 after Ctrl-C, so the requested normal shutdown proof failed even though the old cleanup exception was absent.

Other warnings/deviations:

- A preliminary simulator-only attempt omitted the standard user home from its clean environment, so Gazebo GUI setup failed; it was stopped before SLAM/Nav2/RViz/watchdog launch. The valid retry retained the actual user home without changing shell startup files.
- Several passive diagnostic probe attempts had CLI quoting/service timing failures and were retried correctly. They published nothing and changed no stack state.
- SLAM retained the known configured 0.0 m versus supported 0.9 m minimum-range warning.
- RViz logged one startup old-transform scan drop; its live Global Status later remained `Ok`.
- Bounded `topic hz` probes ended by timeout and can emit a wait-set diagnostic during their own teardown.
- Gazebo retained known controller-period, control-plugin rename, transient IMU, and software-rendering diagnostics.

#### Artifacts and Classification

Temporary evidence: `/tmp/safir_p1a_shutdown.2jIOI7/` contained launch logs, GUI screenshots, parameter results, map/TF/rate/graph probes, watchdog events, and cleanup checks. It was not moved to persistent bulk storage.

Raw bag: `not_collected: stationary preflight did not request a bag`

Path length, goal time, navigation error, coverage, energy, and resource metrics: `not_applicable`; no goal or motion experiment occurred.

GPU metrics: `not_collected: approval absent`

Success: `false` for P1-A because the watchdog did not reach `READY` and did not exit normally.

Post-run validation: `infrastructure_failure`

Validation reason: Watchdog lifecycle-readiness monitoring prevented a safe start and forced its abort path despite independent evidence that all nine Nav2 lifecycle nodes were active. No conclusion about navigation performance is permitted. The retained evidence is sufficient to identify the P1-A blocker and confirm no motion occurred.

#### Interpretation

Conclusion: The stationary simulation, visualization, mapping, TF, sensing, costmap, command-isolation, and conservative-limit baselines remained healthy. The prior duplicate-subscription exception did not recur, but r03 cannot validate normal watchdog shutdown because a new/previously latent lifecycle-readiness initialization failure caused abort code 42 first. P1-A remains failed and P1-B remains blocked.

Next action: Diagnose and statically validate the watchdog's lifecycle-readiness initialization failure using the r03 evidence, without running P1-B or any robot motion.

---

### Experiment: `20260831T150113Z_j100_p1a-stationary-preflight_r04`

Status: `valid — P1-A gate PASS`

Date: 2026-08-31

UTC start/end: 2026-08-31T15:01:13Z / 2026-08-31T15:21:17Z

Local timezone: America/Toronto, EDT (UTC-04:00)

Git commit: `89ba1f645e851d5884e708840b98fe3d4692137e`

Branch and dirty state: `main`; dirty before the run. Existing repository changes were preserved. The pre-run tracked diff SHA-256 was `8229e281e54a27b4dbad2489f766cf36ec88fa12fb94e84d06b03b061744789d`; untracked files are not represented by that digest. The digest was unchanged after runtime shutdown and before this documentation update.

Platform: simulated Clearpath Jackal J100 (`j100_0000`)

Environment: Ubuntu 22.04; ROS 2 Humble; clean `env -i` Bash with only `/opt/ros/humble/setup.bash` and `ros2_ws/install/local_setup.bash`; no Conda, Project-Zero, or unrelated overlay; standard user home retained for Gazebo GUI state; ROS domain 104; `ROS_LOCALHOST_ONLY=1`; `ROS2CLI_DISABLE_DAEMON=1`; Gazebo partition `safir_p1a_r04_20260831`; visible GUIs requested software rendering with `LIBGL_ALWAYS_SOFTWARE=1`

Planner: repository `resource_aware_bringup/j100_nav2_first_motion.launch.py`; navigation interfaces were inspected but no action was invoked

Baseline: `pre-B0 Phase 1 P1-A stationary lifecycle-readiness and shutdown revalidation r04`

Operator/observer: Codex under the user's explicit stationary simulation authorization

#### Objective and Hypothesis

Objective: Repeat only the stationary P1-A stack after the deterministic lifecycle-readiness fix, prove that all nine required lifecycle nodes become ACTIVE in both independent and watchdog diagnostics, prove watchdog `READY` and a healthy 30–60-second observation, then prove normal watchdog code-0 teardown before stopping the rest of the stack.

Alternative hypothesis: The corrected watchdog tolerates bounded startup discovery, reports all nine required nodes ACTIVE, reaches and sustains `READY`, and exits normally without initialization timeout, stuck `GetState` future, duplicate cleanup, or external-shutdown exception while the complete simulation remains stationary.

Null hypothesis: Any stationary runtime gate fails, the watchdog does not reach or sustain `READY`, shutdown is abnormal, a required node is not ACTIVE, or any nonzero command or unexpected motion occurs.

Primary metric: Watchdog lifecycle diagnostics show the exact nine-node ACTIVE set followed by `READY`, and the child exits cleanly with launch status 0 after the stationary interval.

Abort criteria: Any navigation goal, intentional or unexpected velocity, visual movement, watchdog abort, TF/map/scan/costmap/lifecycle failure, missing GUI, or unsafe process condition. No retry to motion was authorized.

#### Configuration and Controls

Simulation: `resource_aware_bringup/j100_first_motion_simulation.launch.py`, warehouse world, repository command isolation, and repository conservative platform-controller configuration.

SLAM: packaged `slam_toolbox/async_slam_toolbox_node` with lidar3d scan, `base_link`/`odom`/`map`, and namespaced TF remaps.

Nav2: repository first-motion launch, conservative parameters, and both no-recovery behavior trees.

Visualization: repository `j100_phase1_rviz.launch.py` and `j100_nav2_phase1.rviz`; Gazebo and RViz were visible together with the robot in view.

Watchdog: corrected repository launch, YAML, and script containing deterministic namespaced lifecycle discovery/retry and the prior idempotent cleanup fix. Thresholds, lifecycle node set, initialization deadline, stationary qualification, and goal timeout were unchanged.

Selected source hashes:

```text
d600ce9c58b221f66b72b5e6e92828bfd2b665ea9eabef0dd34c391d5decca5c  j100_nav2_first_motion.yaml
b63599c95e5867896d4fa056500440bc99acb46c828d5f256c2d4c76ede9776e  j100_first_motion_control.yaml
f08e9cff17e335683dc0682c2989e9edcbbc215e0c611de6d50f48c638f33608  j100_first_motion_watchdog.yaml
24a97c5a50c9906b7b6fc0abe39321d2941c2f9dd28e1213956917280a5fca2f  j100_first_motion_no_recovery.xml
e14c6c19fc690d7ed558e83cbdaf1153923b8cad100ac21761fa41fca3848ede  j100_first_motion_through_poses_no_recovery.xml
b37c3d9fee3cb26cd558e83cbdaf1153923b8cad100ac21761fa41fca3848ede  j100_first_motion_watchdog.py
56e9d37e28f93744e0c4a9042a04983365d26d26c5d6cd971b5d0cf0fe226c80  j100_nav2_phase1.rviz
d09d0bcae185634cf8d2e65c8f936df3b183408042da3159e95d5886a4314b1c  j100_map_freshness_probe.cpp
```

All runtime inspection was passive. No parameter, package, system, robot, storage, NVIDIA, CUDA, `nvcc`, firmware, power, or GPU configuration/query command was used.

#### Safety and Approvals

Execution type: `simulation-only, stationary`

Navigation and velocity: No `NavigateToPose`, `ComputePathToPose`, `FollowPath`, teleop, or publisher command was invoked. No intentional `cmd_vel` was sent. The watchdog never entered an abort or safety-stop path.

Physical robot: No physical endpoint, controller, or command was used. ROS communication was localhost-only in an isolated domain.

Visualization: Gazebo and RViz were present throughout the live observation. Gazebo displayed the warehouse J100. RViz Global Status was `Ok` with RobotModel, TF, lidar3d LaserScan, SLAM Map, Global Costmap, Local Costmap, and Global Plan enabled. The visible Gazebo Teleop panel was never touched; its bridge output was quarantined on an isolated topic with no subscriber.

#### Results

| Required item | Runtime evidence | Result |
|---|---|---|
| Gazebo visible | Gazebo window `1846x1016` initially and visible beside RViz during monitoring; warehouse J100 visibly stationary | **PASS** |
| RViz visible | RViz window present; Global Status `Ok`; required robot, TF, scan, map, costmap, and plan displays enabled/rendered | **PASS** |
| Robot stationary | No visual movement; zero command values; raw displacement `1.46e-16 m`, filtered displacement `1.52e-6 m` | **PASS** |
| SLAM | `slam_toolbox` accepted the lidar and continuously supplied map/TF | **PASS** |
| Map freshness | Initial and final transient-local probes each received a retained map plus a strictly newer map; final refresh gap `2.14925 s`, age `0.033 s`, sole publisher `slam_toolbox` | **PASS** |
| TF | Repeated current `map→base_link` transforms resolved with identity pose while stationary | **PASS** |
| LiDAR | 121 unique-stamped LaserScan samples in six seconds; visible in RViz | **PASS** |
| Nav2 | Lifecycle manager reported managed nodes active; independent probes returned ACTIVE ID 3 for all nine nodes both before watchdog launch and at final live check | **PASS** |
| Local costmap | 11 unique-stamped occupancy grids in six seconds; visible in RViz | **PASS** |
| Global costmap | Four unique-stamped occupancy grids in six seconds; visible in RViz | **PASS** |
| Runtime limits | DWB, velocity smoother, and platform controller all returned the approved limits; both platform velocity and acceleration enforcement flags were true | **PASS** |
| Recovery restrictions | `behavior_plugins=['wait']`; action inventory had Wait and no Spin, BackUp, DriveOnHeading, or AssistedTeleop | **PASS** |
| Command isolation | Controller server → velocity smoother → twist mux → platform controller was the sole intended autonomous path; competing Gazebo/marker/joy/behavior outputs had zero subscribers or zero publishers on disabled inputs | **PASS** |
| Watchdog lifecycle diagnostic | Temporary per-node `DISCOVERING`/pending states recovered; exact log: `Lifecycle readiness: all nine required nodes ACTIVE` | **PASS** |
| Watchdog READY | Exact log: `READY: the watchdog may now monitor exactly one NavigateToPose goal`; retained event state exactly `READY` | **PASS** |
| Watchdog runtime | Sustained healthy READY state throughout the complete stationary observation; no false trigger or abort | **PASS** |
| Unexpected nonzero velocity | Every command message observed had exactly zero linear and angular values; no goal status appeared | **NO** |
| Watchdog shutdown | Child logged `process has finished cleanly`; launch session returned 0; no initialization timeout, stuck future, `ValueError`, `list.remove`, traceback, or `ExternalShutdownException` | **PASS** |
| Final cleanup | All recorded roots stopped; no Gazebo/RViz window; domain 104 node list empty | **PASS** |

The independently queried lifecycle service set was exactly:

```text
/j100_0000/controller_server/get_state                         active [3]
/j100_0000/smoother_server/get_state                           active [3]
/j100_0000/planner_server/get_state                            active [3]
/j100_0000/behavior_server/get_state                           active [3]
/j100_0000/bt_navigator/get_state                              active [3]
/j100_0000/waypoint_follower/get_state                         active [3]
/j100_0000/velocity_smoother/get_state                         active [3]
/j100_0000/local_costmap/local_costmap/get_state               active [3]
/j100_0000/global_costmap/global_costmap/get_state             active [3]
```

`/j100_0000/lifecycle_manager_navigation` was correctly excluded because it is not a LifecycleNode.

Exact effective safety parameters:

```text
controller_server / FollowPath
  max_vel_x: 0.25
  max_vel_theta: 0.40
  max_speed_xy: 0.25
  acc_lim_x / decel_lim_x: 0.50 / -0.50
  acc_lim_theta / decel_lim_theta: 0.50 / -0.50

velocity_smoother
  max_velocity: [0.25, 0.0, 0.40]
  min_velocity: [0.0, 0.0, -0.40]
  max_accel: [0.50, 0.0, 0.50]
  max_decel: [-0.50, 0.0, -0.50]
  smoothing_frequency: 20.0
  feedback: OPEN_LOOP

platform_velocity_controller
  publish_limited_velocity: true
  linear.x velocity enforcement: true, range [0.0, 0.25]
  linear.x acceleration enforcement: true, range [-0.50, 0.50]
  angular.z velocity enforcement: true, range [-0.40, 0.40]
  angular.z acceleration enforcement: true, range [-0.50, 0.50]

behavior_server
  behavior_plugins: [wait]
```

Observed command graph:

```text
controller_server
  -> /j100_0000/cmd_vel_nav
  -> velocity_smoother
  -> /j100_0000/cmd_vel
  -> twist_mux
  -> /j100_0000/platform/cmd_vel_unstamped
  -> platform_velocity_controller
  -> simulated wheels
```

The isolated/disabled endpoints remained non-actuating: behavior, Gazebo Teleop, joy, and marker source topics had no subscribers; disabled mux inputs had no publishers; and the isolated direct-model bridge input had no publisher.

#### Stationary Observation

The uninterrupted passive probe ran for `60.002120472 s`. `/clock` supplied 20,000 samples and advanced `59.997 s`. The downstream `/j100_0000/platform_velocity_controller/cmd_vel_out` supplied 2,811 samples with exact maximum linear and angular command values `0.0`. Idle upstream command topics supplied no messages, so they could not contain a nonzero command.

Raw platform odometry supplied 2,811 samples, maximum displacement `1.4561e-16 m`, maximum linear velocity `3.3971e-18 m/s`, and maximum yaw change `4.0364e-17 rad`. Filtered odometry supplied 2,901 samples, maximum displacement `1.5193e-6 m`, maximum reported estimator velocity `5.1923e-4 m/s`, and zero yaw change. This is numerical estimator noise far below the stationary thresholds and was not a command or unexpected motion event. No nonempty NavigateToPose goal status appeared. The watchdog event history was exactly `[READY]`.

#### Shutdown and Warnings

The shutdown stages were watchdog, Nav2, SLAM, then RViz/Gazebo. The watchdog child finished cleanly and its wrapper returned 0. Nav2 lifecycle nodes deactivated and cleaned up; every child reported clean finish. SLAM returned 0. RViz reported clean finish. The simulator wrapper returned 0; the Gazebo child reported expected `-2` from controlled SIGINT, consistent with prior valid shutdown records. No task root, GUI window, or ROS node remained.

Nonblocking warnings retained for regression comparison:

- Watchdog lifecycle clients briefly reported legitimate `DISCOVERING` and pending states; the slowest observed request was pending for 1.650 seconds before all nine nodes were confirmed ACTIVE. This recovered inside the unchanged timeout and is positive evidence for the fix, not a lockup.
- SLAM logged its known configured 0.0 m versus supported 0.9 m minimum-range warning and one startup queue-full scan drop.
- RViz logged isolated startup old-transform drops and later queue-full drops while Nav2/SLAM were already being stopped ahead of RViz under the requested shutdown staging. Required live displays and sampled topics passed before shutdown.
- Gazebo retained known control-plugin/controller-period, transient sensor, material, and software-rendering diagnostics. No GPU information or configuration was queried.
- The Gazebo Teleop panel remained visible but unused; its command bridge was isolated from the autonomous chain.

#### Artifacts, Metrics, and Classification

Temporary evidence: `/tmp/safir_p1a_r04.oYy2e8/` contained launch logs, GUI captures, lifecycle/parameter/action/graph probes, map/TF/topic activity evidence, watchdog event and shutdown evidence, the passive stationarity result, and final cleanup checks. It was not moved to persistent storage.

Raw bag: `not_collected: stationary preflight did not request a bag`

Planned goal distance, actual path length, completion time, final pose/yaw error, replans, and recoveries: `not_applicable`; no navigation goal or motion occurred.

Mission area coverage, energy, CPU, RAM, and temperature: `not_collected`; outside this stationary watchdog regression.

GPU metrics: `not_collected: approval absent`

Success: `true` for the P1-A stationary safety gate.

Post-run validation: `valid`

Validation reason: Every required stationary simulation, visualization, sensing, mapping, TF, costmap, lifecycle, command-isolation, conservative-limit, no-recovery, watchdog READY/runtime, zero-command, normal watchdog shutdown, and final cleanup gate produced interpretable positive evidence. No authorized-motion boundary was crossed.

#### Interpretation

Conclusion: The r02 duplicate-cleanup and r03 lifecycle-readiness blockers are closed at full-stack stationary runtime. P1-A is **PASS**. This result validates infrastructure readiness only; it provides no navigation-performance evidence and does not complete Phase 1.

Does the result support the hypothesis?: Yes. The watchdog recovered from bounded lifecycle service discovery, confirmed the exact nine ACTIVE nodes, sustained READY, and shut down normally while the simulator remained stationary.

Threats to validity: Single stationary simulation run; temporary rather than archived raw evidence; no commanded trajectory; abort/cancel behavior was not exercised; estimator noise was interpreted by documented thresholds; no physical robot; CPU/resource telemetry outside scope; GPU status deliberately unknown.

Next action: Execute exactly one controlled P1-B 1–2 m Nav2 simulation test under the approved first-motion protocol with Gazebo/RViz visible and the watchdog active; do not begin any real-robot test.

---

### Experiment: `20260831T182123Z_j100_warehouse_p1b_r01`

Status: `aborted`

Date: 2026-08-31

UTC start/end: 2026-08-31T18:21:23Z / 2026-08-31T19:09:31Z

Local timezone: America/Toronto (UTC-04:00)

Git commit: `89ba1f645e851d5884e708840b98fe3d4692137e`

Branch and dirty state: `main`; dirty before execution with the documented Phase 1 watchdog, safety-profile, visualization, and documentation work plus unrelated existing changes. No commit or push was performed.

Platform: Clearpath J100 warehouse simulation in Gazebo Fortress; no physical robot endpoint was used.

Environment: clean ROS 2 Humble plus repository overlay, `ROS_DOMAIN_ID=105`, `ROS_LOCALHOST_ONLY=1`, no Conda or Project-Zero overlay.

Planner: Navfn global planner, DWB local controller, repository velocity smoother, and no-recovery behavior trees.

Baseline: `B0`

Operator/observer: Codex under continuous visible Gazebo/RViz supervision.

#### Objective and Hypothesis

Objective: Execute exactly one live-map-selected, approximately 1–2 m, mostly forward NavigateToPose goal with the P1-A-validated conservative stack, measure the resulting motion, verify a safe stop, and classify P1-B.

Alternative hypothesis: The simulated J100 reaches one safe short goal within 60 seconds, remains inside the approved command envelope, uses no recovery, retains healthy SLAM/TF/Nav2 state, stops, and completes watchdog and stack shutdown normally.

Null hypothesis: A pre-motion gate fails, navigation fails, any safety criterion triggers, the robot does not stop, required evidence is missing, or shutdown is not clean.

Independent variable: One NavigateToPose goal selected from the live mapped warehouse floor.

Primary metric and expected direction: Successful terminal NavigateToPose state with zero safety aborts and a stopped robot.

Secondary metrics: Goal distance, filtered-odometry path length, completion time, terminal pose error, command/odometry maxima, finite-difference acceleration, replans, recoveries, TF/lifecycle failures, watchdog events, and SLAM known-cell change.

Success criteria: All pre-motion gates pass; exactly one accepted goal; Nav2 reports `SUCCEEDED` within 60 seconds; no safety event, recovery, unexpected motion, TF/lifecycle failure, or visibility loss; robot stops; watchdog and stack exit normally.

Abort/invalidation criteria: The registered P1-B protocol, including any watchdog `ABORT` or safety event. Classification precedence is safety, infrastructure, invalid, deviations, then valid.

Planned repetitions and seed: One run, one goal, no second attempt; simulator seed was not exposed by the verified launch and is recorded as `not_collected`.

#### Configuration and Controls

Configuration: Repository first-motion simulation, conservative Nav2/controller profiles, no-recovery trees, corrected watchdog, and Phase 1 RViz profile. Effective limits were 0.25 m/s linear, 0.40 rad/s angular, and approximately ±0.50 m/s² and ±0.50 rad/s² at the enforcing downstream layers. Behavior server exposed `wait` only.

World/map/route and revision: Clearpath warehouse world with online SLAM Toolbox map. The route was selected from the live map before submission and then frozen. Selection preceded acceptance by 262.260 simulation seconds; the send gate revalidated map/costmap/TF/pose freshness, and offline comparison found the selection map byte-identical to the last pre-acceptance map.

Initial state/pose: map frame `(x=0.000003389 m, y≈0 m, yaw≈0 rad)` at action submission.

Mission budget and return reserve: One goal; 60-second monotonic wall-clock timeout; return reserve `not_applicable` for this short simulation sanity test.

Sensors, topics, and logging rates: The ROS bag contains the required clock, raw/filtered odometry, lidar3d LaserScan, TF/static TF, map/map metadata, local/global costmaps, plan, all five command-chain stages, NavigateToPose status/feedback, watchdog events, and lifecycle transition evidence. PointCloud2 and camera streams were not recorded.

Controlled variables: Same P1-A warehouse configuration, clean Humble overlay, isolated command graph, conservative profiles, live SLAM, visible Gazebo/RViz, one forward goal, and no teleoperation/manual velocity publication.

Known uncontrolled variables: Simulator scheduling and estimator numerical noise; no explicit simulator seed; known occasional scan message-filter and EKF update-rate diagnostics.

Commands: Exactly one NavigateToPose action request. No manual `cmd_vel`, teleop input, NavigateThroughPoses request, recovery action, or physical-robot command.

Deviations from registered plan:

- The first action-supervisor invocation failed closed before action submission because it had not yet discovered the transient-local `/map` stream. Its record proves `send_goal_calls=0`; the live map gate was re-established and the supervisor was restarted without motion. The atomic send guard then allowed exactly one action request.
- Goal selection was not immediate: the persisted selection map stamp was 1866.402 simulation seconds and acceptance bag time was 2128.662 seconds. The goal was not changed, the map remained byte-identical, and the supervisor revalidated fresh map/costmap/TF streams plus an effectively unchanged start pose at the send gate.
- The selected corridor used an exact-free 0.36 m circular footprint, conservatively exceeding the configured rectangular footprint corner radius. Unknown/low-probability cells existed outside that swept footprint, while the persisted selector evidence proves the preregistered mapped-obstacle clearance threshold of at least 0.8 m.
- The required bag captured the actual first-motion isolated/disabled command endpoints rather than nonexistent pre-remap competing-source names. The observed autonomous command chain matched the Mermaid baseline; no architecture document was altered.
- The watchdog did not complete normal post-goal stop confirmation, and the Gazebo GUI faulted during teardown, as detailed below.

#### Safety and Approvals

Execution type: `simulation`

Physical-robot motion approval: `not_applicable`; no physical robot was discovered, addressed, or commanded.

Safety operator and emergency-stop check: Continuous visible simulation supervision; watchdog armed and `READY`; task-owned Nav2/simulator processes available for stop. A physical emergency stop was not applicable.

GPU approval: `absent`

GPU use/telemetry: `not_collected: GPU approval absent`; no GPU, NVIDIA, CUDA, or `nvcc` query or modification occurred. GUI-only software rendering was requested through `LIBGL_ALWAYS_SOFTWARE=1`.

Safety events: One watchdog `COMMAND_STOP_TIMEOUT` after Nav2 had reported terminal success. The watchdog confirmed both cancel service responses and lifecycle pause. Zero commands plus raw/filtered odometry and visual evidence independently showed the robot stopped before manual watchdog termination, but formal `ABORT_STOP_CONFIRMED` did not occur.

#### Artifacts

Experiment metadata/configuration: `experiments/20260831T182123Z_j100_warehouse_p1b_r01/` — includes `manifest.yaml`, experiment notes, command chronology, configuration hashes, validation, goal/acquisition scripts, the atomic send guard, and result transcripts. Configuration files were not copied before execution; this is retained as a provenance limitation.

Raw ROS bag/telemetry: `rosbags/20260831T182123Z_j100_warehouse_p1b_r01/` — 654,372 messages, 545,804,288-byte SQLite bag, 1,060.509 seconds of simulation time.

Derived results: `results/20260831T182123Z_j100_warehouse_p1b_r01/` — metrics JSON/CSV, events CSV, summary, reproducible analysis output, and analysis manifest.

Analysis script commit/configuration: Run-scoped `analyze_p1b_bag.py` SHA-256 `f2b758001033351f77bb3e327c9965155becd40d185b5e5640c3331a75fea945`; exact invocation, input/output hashes, windows, and definitions are in `results/20260831T182123Z_j100_warehouse_p1b_r01/analysis_manifest.yaml`.

Checksums or manifest:

```text
4b3b34f98cc41df7fbde50758ede82b36f67e9f1a54c2d422f0368b76a68595a  selected_goal.json
c476ec749615d30d8df634345f23bdb3134f056bb980bf7b4579feb0ed9508ea  navigate_to_pose.send_guard
bff3c818d547bd97607553fb48158ebb819e50127e1c897bf1fb6833dc567643  one_goal_result.json
96e4921dd4ceda2de9e673e91e2c834dde79e0de9c4372f9db800bc5b505e1dd  one_goal_result_goal01.json
749c6d54443ca9c11629fcaf4f2c0d293093edefc06198f5e1946005c20697b5  metadata.yaml
3a18bd4b1d0e2e6b2970d3603dd569a9da373660c43f488960b4e1e789a4871e  20260831T182123Z_j100_warehouse_p1b_r01_0.db3
```

#### Results

The pre-motion gate passed. Gazebo and RViz were visible side by side with the J100 stationary and all required RViz layers rendered. SLAM produced repeated current maps; map→odom→base_link TF, lidar, and both costmaps were healthy. All nine required Nav2 lifecycle nodes were ACTIVE. Runtime safety limits, command isolation, wait-only/no-recovery configuration, action interfaces, and watchdog `READY` were verified. No nonzero command or unexpected motion occurred before the goal.

The safest qualifying live-map goal was the shortest forward candidate: 1.0 m with effectively zero yaw change. Its swept map footprint was exactly known free, both costmap centerlines were zero, swept costmap footprints contained no unknown/inscribed/lethal cell, and mapped occupied-cell clearance was at least 0.8 m. Exactly one goal UUID, `f20f03ea65864e349c294774c0994e5c`, was accepted.

| Metric | Value | Unit/source/definition |
|---|---:|---|
| Commanded goal distance | 1.000000 | m; Euclidean map-frame start-to-goal distance |
| Actual path length | 0.735565 | m; registered filtered-odometry increments ≥0.001 m from acceptance through the supervisor's 10-second post-terminal observation; formal watchdog settled-stop confirmation did not occur |
| Unfiltered sampled path | 0.746214 | m; all adjacent filtered-odometry increments over the same window |
| Completion time | 3.360597 | s; monotonic wall time from acceptance to action terminal state |
| NavigateToPose result | `SUCCEEDED` | action status 4 |
| Final position error | 0.258405 | m; Euclidean map-frame goal-to-final-pose error |
| Final yaw error | 0.067187 / 3.8495 | rad / deg; wrapped absolute error |
| Maximum commanded linear velocity | 0.250000 | m/s; `/cmd_vel_nav`, smoothed, and platform-controller output maxima |
| Maximum commanded angular velocity | 0.147368 | rad/s; `/cmd_vel_nav`, smoothed, and platform-controller output maxima |
| Maximum filtered-odometry linear/angular velocity | 0.246655 / 0.150782 | m/s / rad/s |
| Maximum final controller linear/angular acceleration | 0.500000 / 0.500000 | m/s² / rad/s²; adjacent-sample finite difference |
| Maximum smoothed linear/angular acceleration | 0.520833 / 0.520833 | m/s² / rad/s²; 0.025 command increments across observed 0.048 s simulation-time intervals |
| Maximum upstream controller linear/angular acceleration | 0.548246 / 2.476780 | m/s² / rad/s²; pre-smoother adjacent-sample finite difference during the commanded trajectory |
| Replans | 3 | four distinct `/j100_0000/plan` messages minus initial plan |
| Recoveries | 0 | NavigateToPose feedback maximum; no velocity-producing behavior endpoint |
| TF failures | 0 | action-supervisor probes during the goal |
| Lifecycle failures before safety pause | 0 | all required nodes remained healthy until watchdog-requested pause |
| Unexpected motion events | 0 | visible and telemetry supervision |
| SLAM map growth | 0 cells / 0.000 m² | acceptance and final analysis maps had identical geometry and byte-identical 301,297-cell data; 7,982 known cells, zero changed and zero unknown→known cells |
| Minimum obstacle clearance during motion | `not_available` | no versioned scan/TF/footprint derivation was preregistered or preserved; selection proves mapped clearance ≥0.8 m only |
| Explored area / coverage | `not_applicable` | this was a navigation sanity test, not an exploration trial |
| Total energy / area per energy | `not_collected` | outside P1-B scope |
| CPU / CPU time / RAM / temperature | `not_collected` | resource-monitor baseline is not yet implemented |
| GPU metrics | `not_collected: GPU approval absent` | prohibited scope |
| Success | `false` for the P1-B gate | Nav2 succeeded, but the registered protocol requires no safety abort and clean shutdown |
| Interventions | 1 safety abort; 1 manual watchdog SIGINT after verified stop | watchdog and operator process control |
| Return outcome | `not_applicable` | no return behavior in this single-goal sanity test |

Terminal state and reason: Nav2 terminal status `SUCCEEDED`; overall experiment terminal classification `aborted_for_safety` due watchdog `COMMAND_STOP_TIMEOUT` approximately 1.023 seconds later.

Intervention timestamps/categories: Watchdog observed terminal success at monotonic `76192.915052`, latched the stop-verification abort at `76193.938536`, confirmed both action cancel responses and lifecycle pause, and emitted `STOP_REQUESTS_CONFIRMED`. It did not emit `ABORT_STOP_CONFIRMED` or auto-exit; after independent zero-command/odometry evidence, it was stopped by SIGINT and returned its designed abort code 42.

Return trigger, completion, and reserve: `not_applicable`.

Problems:

- `/j100_0000/cmd_vel_nav` held a zero last value but produced no *new* zero after terminal status. Every required downstream command stage produced a fresh zero. The watchdog therefore latched `COMMAND_STOP_TIMEOUT`, paused Nav2, and remained alive because its stop-confirmation rule continued to require that missing upstream publication.
- Post-abort stationarity nevertheless passed independently: during the live three-second observation, all 97 observed command messages were zero and filtered displacement was `9.47e-7 m`. A separate 2.982-second bag window after the abort contained 143 raw-odometry samples with zero displacement and only numerical-scale velocity, plus 150 filtered samples with `1.07e-6 m` maximum displacement and `0.000363 m/s` maximum linear velocity. Formal watchdog stop confirmation still failed because of the missing new upstream zero publication.
- Nav2, SLAM, and RViz exited normally. Gazebo's server and controllers shut down and no task process/node remained, but the Gazebo GUI emitted a teardown segmentation fault. Clean shutdown is therefore recorded as FAIL.
- Nonblocking scan old-transform/queue-full and EKF update-rate warnings occurred without map, TF, lidar, costmap, navigation, or visible-corridor failure.

Data quality limitations: Single run; no explicit simulator seed; exact full launch command lines/parent PIDs, selection TF timestamp, and individual selection costmap timestamps were not persisted; configuration files were hashed but not copied before execution from the dirty worktree; finite-difference acceleration depends on sampled simulation timestamps; minimum executed-route clearance is unavailable; visual frame capture was temporary; final position reflects the configured 0.30 m goal tolerance; no resource or GPU telemetry was collected.

Post-run validation: `aborted_for_safety`

Validation reason: Classification precedence requires `aborted_for_safety` because a watchdog safety event occurred. Nav2's successful result, bounded motion, and verified stop remain usable diagnostic evidence but cannot pass P1-B.

#### Interpretation

Conclusion: The isolated Nav2 command path planned and completed one controlled 1.0 m forward simulation goal within its velocity envelope and the final platform-controller acceleration envelope, without recovery, TF/lifecycle failure, corridor departure, or collision. P1-B does not pass because the watchdog's post-terminal command-stop semantics reject a controller publisher that ceases after publishing zero, and full clean shutdown also had a Gazebo GUI teardown fault.

Does the result support the hypothesis?: Partially. Navigation behavior and motion limits support it; the required no-abort and clean-shutdown conditions do not.

Threats to validity: One short route; warehouse simulation only; no explicit seed; loose 0.30 m Nav2 goal tolerance relative to the 1.0 m goal; unknown map cells outside the swept footprint; temporary visual evidence; no physical-robot evidence; no resource telemetry.

Next action: Diagnose and statically correct the watchdog's post-terminal zero-publication ownership/timeout semantics so a publisher that has already issued zero and then legitimately stops cannot prevent safe-stop confirmation, while retaining fail-safe downstream and odometry checks; do not run another motion test yet.

---

### Amendment: P1-B r01 watchdog stop-confirmation static remediation

Date: 2026-09-02

Related experiment: `20260831T182123Z_j100_warehouse_p1b_r01`

Amendment type: Later static software remediation; **not** a new runtime experiment.

Original record: Unchanged. P1-B r01 remains `aborted_for_safety` after the watchdog's `COMMAND_STOP_TIMEOUT`; P1-B remains not passed and P1-C remains blocked.

Additional evidence: Read-only bag inspection placed the final upstream `/j100_0000/cmd_vel_nav` zero 0.039 seconds before the NavigateToPose terminal-status message. The downstream smoothed, muxed, and final controller stages produced post-terminal zeros, and raw plus filtered odometry independently confirmed stationarity. Source inspection showed that the terminal callback reset every command stage's zero flag and then required a message timestamp at or after that callback, so a controller_server that had already emitted zero and legitimately stopped publishing could never satisfy the upstream predicate.

Remediation: The watchdog now treats only `/j100_0000/cmd_vel_nav` as a terminal-quiescent, non-actuating upstream source. An ordinary terminal may use its retained zero only when the finite zero was received during the active goal and within the existing one-second interval before terminal, its publisher is still present, and no later nonzero was seen. This exception is not available during an abort. Every active downstream stage still requires an explicit post-terminal zero within one second; the optional direct platform path cannot qualify from a retained nonzero. Both odometry streams must remain fresh, settle within the unchanged limits/deadline, and complete the two-second hold. Any nonzero command, stale evidence, missed deadline, or failure to settle remains fail-safe. Formal confirmation records the per-topic command and odometry evidence; normal terminal confirmation schedules code-0 shutdown, while any latched abort remains code 42. An abort that predates stop verification may auto-exit after strict evidence and confirmed stop requests; a stop-verification failure itself deliberately remains alive for human shutdown rather than being retrospectively downgraded.

Static validation: Python compilation and `ament_flake8` passed. All 59 package tests passed: 15 lifecycle-readiness tests, six cleanup tests, and 38 focused stop-confirmation tests covering r01-style upstream silence, terminal-epoch evidence capture, safe later zeros, unsafe/stale upstream evidence, strict downstream zeros and nonzeros, continuous downstream zeros, deadline boundaries, the optional direct path, raw and filtered motion/staleness, delayed confirmation, settle timeout, formal normal/abort confirmation, latched stop-evidence failure, locked topic policy, and normal/abort exit codes. A clean ROS 2 Humble `colcon build --symlink-install` and `colcon test` passed. Static AST inspection confirms the watchdog still has only its `std_msgs/msg/String` event publisher and no robot-motion publisher or navigation action client.

Runtime and safety scope: No Gazebo, RViz, SLAM, Nav2 runtime, goal, intentional `cmd_vel`, simulator movement, or physical robot was used. No package, GPU/CUDA, system, or storage configuration was changed.

Impact on original conclusion: None. Static tests demonstrate the intended prospective semantics but cannot reclassify an immutable completed run or prove runtime timing. P1-B r01 remains `aborted_for_safety`; P1-B remains **NOT PASSED** pending one separately authorized runtime rerun.

Next action: Separately authorize and repeat only P1-B with the corrected watchdog, preserving the one-goal and visible-supervision protocol, to validate formal stop confirmation and normal watchdog shutdown at runtime.

---

### Amendment: P1-B r01 stage-aware stop-convergence correction

Date: 2026-09-02

Related experiment: `20260831T182123Z_j100_warehouse_p1b_r01`

Amendment type: Correction and completion of the later static software remediation; **not** a new runtime experiment.

Original record: Unchanged. P1-B r01 remains `aborted_for_safety` after the watchdog's `COMMAND_STOP_TIMEOUT`; P1-B remains not passed and P1-C remains blocked.

Correction to prior amendment: Commit `ff3e317` fixed the ownership of the pre-terminal upstream `/j100_0000/cmd_vel_nav` zero, but retained a global post-stop-nonzero latch. The immutable r01 trace contains legitimate asynchronous downstream convergence after terminal success: smoothed and muxed command stages reached zero at +0.267 seconds and final platform-controller output reached zero at +0.318 seconds, after bounded nonzero samples through +0.297 seconds. Exact replay demonstrated that `ff3e317` would label that convergence `POST_STOP_NONZERO_COMMAND`, so it was only a partial fix.

Completed remediation: The ordinary-terminal upstream source qualifies only from its recent valid pre-terminal zero with publisher presence and no later upstream nonzero. Each active downstream stage may carry bounded, within-limit deceleration until its first explicit zero, which must arrive within the unchanged one-second deadline. That first zero is sticky qualification; any subsequent nonzero is sticky fail-safe reactivation, and stale latest-zero evidence fails with `POST_STOP_COMMAND_STALE`. A later upstream zero cannot replace a missing terminal snapshot. During an abort stop, no upstream snapshot exception is available: every active stage may converge under the existing safety limits but must publish an explicit fresh zero within the deadline. The optional direct platform path remains safe-inactive only with no publisher and no retained nonzero evidence.

Unchanged safety contract: Raw and filtered odometry must remain fresh, enter the existing 0.02 m/s and 0.05 rad/s envelope within two seconds, and hold it continuously for two seconds. Velocity/profile limits, reverse and rotation guards, lifecycle and clock health, required publishers, cancel-all and lifecycle-pause behavior, abort exit 42, normal confirmed-stop exit 0, and the absence of a motion publisher or goal action client are unchanged.

Static validation: Python compilation passed; package-wide `ament_flake8` checked nine files with no problems; all relevant launch Python and YAML files parsed; the exact deterministic r01 replay plus all focused failure paths passed as 52/52 stop-confirmation cases; and clean ROS 2 Humble `colcon build --symlink-install`, `colcon test`, and `colcon test-result --verbose` passed. The integrated result reported 76 results, zero errors, zero failures, and zero skips. Static AST inspection still finds only the `std_msgs/msg/String` event publisher and no navigation action client.

Runtime and safety scope: No Gazebo, RViz, SLAM, Nav2 runtime, simulation, goal, intentional `cmd_vel`, physical robot, package installation, GPU/CUDA access, or storage operation was used.

Impact on original conclusion: None. This correction supplies the complete prospective static contract but does not reclassify an immutable run or prove runtime timing. P1-B r01 remains `aborted_for_safety`; P1-B remains **NOT PASSED** and P1-C remains blocked.

Next action: Separately authorize and repeat only P1-B with the stage-aware watchdog under the existing one-goal and visible-supervision protocol, validating formal stop confirmation and normal watchdog shutdown at runtime.

---

## 2026-09-14 — M1–M3 software preparation

Local historical bags inspected read-only; user confirms field artifacts remain on the laptop. Offline planar patch/label generation and ResNet18/constant training/evaluation implemented. 42 tests passed in the task environment. Deterministic analytic fixture: 6 samples per split; one CPU epoch for each of Mz and Momega; separate fixture-only evaluation. No research performance claim, physical action, simulator launch or upload. See [execution record](M1_M3_EXECUTION.md) and `experiments/20260914_m1_m3_software_readiness/`. M1/M2/M3 research acceptance remains blocked by missing usable inputs.

## 2026-09-14 — Field bag desktop validation

Downloaded only the field LFS recording from `06c944c` in a detached checkout. All three provided hashes and SQL/metadata counts match; all messages decode. No replay or robot commands. New follow-up findings: multiple TF parents for imu_0_link, stationary pitch-rate offset, and negative storage-minus-header offsets. Full report: [field desktop validation](../experiments/20260914_field_desktop_validation/report.md). Research dataset readiness remains blocked.

## 2026-09-14 — Deadline CPU DINOv2 aerial demonstration

- Repository HEAD: `551394005365c2924e0728545aa9bdc57d09a611`, dirty working tree preserved; standalone demo scripts uncommitted.
- Environment: existing HERCULES Husky/UAV simulation, ROS 2 Humble; CPU inference using existing PyTorch environment. No spawn rebuild/configuration change, CUDA installation or Git push.
- Result: **PARTIAL**. Actual camera capture timed out (15-second audit, then 45-second one-frame subscriber). Topic `/drone/camera/downward/image_raw` exists; image dimensions unverified. No AirSim listening ports; latest Unreal log shows Play teardown.
- Software validation: six tests pass; official frozen pretrained DINOv2 ViT-S/14 processes a synthetic geometric test fixture into 925×384 finite embeddings, PCA/K-means representations, synthetic assigned costs and image-grid A*. Fixture is not UAV evidence. CPU load/inference about 0.44 seconds in first smoke run; not a benchmark.
- Parameters: longest side 518, dimensions rounded to 14-pixel multiples, ImageNet normalization, six visual clusters, seed 42, two CPU threads. Costs assigned linearly by arbitrary cluster ID; four-neighbor A* objective `1 + 4 * mean endpoint cost`.
- Metrics: no robot mission, measured traversability labels, metric path/coverage/energy or utilization telemetry; these are not assessed by this offline demo.
- Evidence, pinned model source/weight hash and commands: [demo README](../experiments/aerial_demo/README.md), `experiments/aerial_demo/software_smoke.json`.
- Next: resume existing simulation and capture one real UAV frame, then generate the presentation. Future research associates sparse Husky observations with UAV features; visual clusters alone are not traversability classes.

## 2026-09-15 - DINOv3 aerial representation audit

- Result: **PARTIAL / BLOCKED**. Existing input `experiments/dinov3_uav_demo/input/uav_rgb.png` is 1280x1280 `rgb8`, topic `/drone/camera/downward/image_raw`, frame `Drone1`, but visual/statistical inspection found a near-uniform blue/sky frame, not a representative terrain view. A fresh capture was not promoted over the existing immutable input.
- Model/dependencies: official Transformers DINOv3 classes are available in `transformers 5.17.0`; `torch 2.10.0+cu128`, `torchvision 0.25.0+cu128`, Pillow 12.3.0 and CUDA availability were verified. No DINOv3 checkpoint is cached. `facebook/dinov3-vits16-pretrain-lvd1689m` returned HTTP 401 Unauthorized from the Hugging Face resolver.
- Implementation: `scripts/dinov3_demo/extract_features.py` is a repository-local, configurable frozen-token extractor. It records model/preprocessing/device metadata, saves patch tokens and pixel boxes, and produces PCA/overlay/presentation images plus optional visual terrain feature groups. It was syntax/CLI checked only; no inference was run.
- Safety/scope: no HERCULES or ROS configuration changed; no robot command, training, fine-tuning, traversability prediction, or semantic cluster claim was made. Audit: `experiments/dinov3_uav_demo/audit.json`.
- Next: provide authorized access to the official DINOv3 checkpoint and capture a fresh non-blank UAV terrain frame, then run the extractor and review the spatial PCA figure before associating sparse Husky labels.

## 2026-09-15 — DINOv3 aerial demo: PASS, root causes fixed

See [Current Status](CURRENT_STATUS.md#dinov3-aerial-demo--completed-2026-09-15) for full detail. Summary: fixed Cesium viewport-streaming freefall bug, AirSim ground-lock freeze (mitigated via immediate post-Play takeoff timing), and Husky1 LiDAR zero-return bug (Cesium tileset collision profile). Captured real nadir frame (`/drone/camera/downward/image_raw`, Husky1 visible, real road/grass terrain) and ran `facebook/dinov3-vits16-pretrain-lvd1689m` end-to-end: 196 spatial patch tokens (14x14, 384-dim), PCA and K-means visual groups, all in `experiments/dinov3_uav_demo/results_live/`. Not a traversability result. Command: `bash scripts/dinov3_demo/run_pipeline.sh experiments/dinov3_uav_demo/input/uav_rgb.png experiments/dinov3_uav_demo/results_live`.

## 2026-09-26 — Jackal outdoor session 1 (real robot, asphalt)

- Branch `field/outdoor-s1-20260926`; robot `cpr-j100-0751`; site: road outside 3IT, Sherbrooke; planner: none (human PS4 teleop).
- Result: **capture success with deviations**. 17:52:16–18:38:16 UTC, 2 342 690 messages, 137 GB MCAP on the robot. Three straight lane passes, 0.536–0.540 m/s, 50.6/58.0/50.0 m.
- Metrics: IMU vertical band power 1–20 Hz median 0.294–0.304 (m/s²)² moving vs 0.000408 stationary; GNSS standalone, HDOP 0.94, 10 sats; battery 28.77 → 28.48 V. CPU/GPU/RAM/temperature not measured.
- Deviations: plain `ros2 bag record` on the robot; `imu_0_link` TF conflict present; D435 via manual `rs_launch.py`, no extrinsics; one surface; no UAV video; lane tape length not measured.
- Evidence: [experiment](../../experiments/20260926_jackal_outdoor_s1/README.md), [results](../../results/20260926_jackal_outdoor_s1/README.md); dataset release `field-outdoor-s1-20260926`.

## 2026-10-04 — Jackal live inspection + independent check of outdoor session 1

- Branch `field/jackal-inspection-20261004`; field laptop → robot `cpr-j100-0751` over Ethernet; read-only (no publishing, no config change); robot indoors, parked.
- Live: IMU/odom/joint_states/motor feedback 50 Hz; power and BMS 1 Hz; VLP16 9.9 Hz; `gps_0` NMEA running, status −1 indoors; GQ7 `gps_1` not on USB (driver exits at boot); D435 (no IMU) on USB with no driver; robot clock 3.49 s behind laptop, unsynchronized; `imu_0_link` double parent persists.
- Session 1 recheck (numpy, from clean_v1 tables): 291.7 m driven, 561.8 s moving; battery 63.4 W parked vs 99.4 W moving; per-side motor current sum tracks MCU drive current (r = 0.80, ratio 0.97), so it works as a 50 Hz power proxy; right motor ≈ 2× left current; no negative current; GPS standalone σ ≈ 3.8 m with gaps up to 33 s; one surface only.
- CPU/GPU/RAM/temperature of the robot not logged (load 0.4, 14 GB free RAM at inspection).
- Evidence: [report](../../results/20261004_jackal_field_inspection/FIELD_REPORT.md), [outdoor plan](../../results/20261004_jackal_field_inspection/OUTDOOR_PLAN.md), script `scripts/field/check_outdoor_tables.py`.

## 2026-10-04 — Jackal outdoor session 2 (real robot, grass slope)

- Branch `field/outdoor-s2-20261004`; robot `cpr-j100-0751`; human PS4 teleop, no planner; recorded on the robot.
- Result: **capture success, partial**: grass only, 5 straight passes (3 complete ≈ 55–59 m, 2 short) at ≈ 0.54 m/s; ended when the PS4 controller battery died. No gravel/asphalt, no fast passes, no drone.
- Metrics: bag 4.1 GiB / 1061 s (0.26 GB/min); idle 58–63 W; grass driving 106–128 W ("back" ≈ 20 W more, likely uphill); max pitch 11.9°, roll 7.6°; battery 26.39 → 26.10 V. CPU/GPU/RAM/temperature not logged (robot load ≈ 1.2).
- Deviations: `/j100_0751/tf` not recorded (QoS mismatch; odom and tf_static present); camera fixed level; clock −3.49 s unsynchronized; strip length, robot geometry, e-stop test not logged.
- Evidence: [session notes](../../experiments/20261004_jackal_outdoor_s2/SESSION_NOTES.md); data in release `field-outdoor-s2-20261004`.

## 2026-10-07 — Jackal outdoor session 3 (real robot, drone day)

- Branch `field/outdoor-s3-20261007`; robot `cpr-j100-0751`; human PS4 teleop, no planner; DJI Mini 5 flown by the operator (files not yet logged); robot clock set from NTP laptop (−0.004 s).
- Result: **capture success**: two bags (7.8 + 1.3 GiB, 41 min), ≈ 1.0 km at ≈ 0.53 m/s in long drives with turns; every stream complete incl. `/tf` (117 Hz, QoS override fixed the session-2 loss).
- Metrics: idle 57 W; driving 98–120 W; max pitch 26.8°, roll 21.2°; battery 25.47 → 24.86 V (ended on low battery). CPU/GPU/RAM/temperature not logged.
- Deviations: surfaces per stretch, drone altitude/files/sync, tape lengths, robot geometry and e-stop test not logged during the session; one speed only.
- Evidence: [session notes](../../experiments/20261007_jackal_outdoor_s3/SESSION_NOTES.md); data in release `field-outdoor-s3-20261007`.
## 2026-10-04 — Real Jackal labels for sessions 1 (asphalt) and 2 (grass), supervisor's input/output list

- Branch `field/jackal-s1-s2-labels-20261004`; offline on the desktop; real robot data (j100_0751); no robot contact.
- Result: **labels built for both sessions with the same code** (per 1.5 m patch and 2.5 m segment: time, battery and
  motor energy, Mz 1–20 Hz, Mω, v_ref vs wheel speed, roll/pitch, gyro peaks, LiDAR d_min and area, D435 frames).
  Grass (out, matched pitch) vs asphalt: Mz +0.33 (≈ 2.2×), Mω +0.13 (≈ 2.8×), motor energy ≈ +60 %; uphill on grass
  adds energy (+113 J per 2.5 m) but hardly vibration. One site per surface on different days → not a validated terrain
  result. Speed loss not measurable (wheel odometry, no drone); no gravel, no drone video.
- Releases verified by SHA256; s2 LiDAR converted with velodyne_pointcloud; clock offsets fitted (s2 ≈ −3.46 s).
- Evidence: [results](../../results/20261004_jackal_s1_s2_labels/README.md), [worklog](../../results/20261004_jackal_s1_s2_labels/WORKLOG.md).

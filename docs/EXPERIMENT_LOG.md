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

Experiment metadata/configuration: This entry and the matching status in `docs/CURRENT_STATUS.md` and `docs/PHASES.md`; no separate repository experiment directory was created.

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

Branch and dirty state: `main`; clean before the run; only `docs/CURRENT_STATUS.md`, `docs/EXPERIMENT_LOG.md`, and `docs/PHASES.md` were modified afterward as required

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

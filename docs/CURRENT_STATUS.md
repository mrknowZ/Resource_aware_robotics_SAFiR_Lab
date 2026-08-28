# Current Status

Last updated: 2026-08-28

## Current Phase

**Phase 1: System Setup and Baselines**

The immediate objective is a reproducible Clearpath ROS 2 and Nav2 simulation baseline with resource monitoring. Later ML, aerial-feature, HERCULES, reinforcement-learning, and real-robot phases have not started.

## Known Workstation Information

| Component | Current information |
|---|---|
| Python | 3.10.12 |
| CPU | AMD Ryzen Threadripper 9960X, 24 cores / 48 threads |
| RAM | 125 GiB |
| GPU | NVIDIA RTX PRO 6000-class GPU |
| Primary storage | Root NVMe, approximately 1.9 TB total with approximately 371 GB currently free |
| Secondary device | `/dev/sda`, Seagate `ST24000NM002H-3KS133`, approximately 24 TB / 21.8 TiB physical capacity |
| Secondary filesystem | Existing FAT32/vfat filesystem with approximately 2 TB usable filesystem capacity |
| Secondary mount | `/media/holetown/F0FD-3C17`, approximately 994 GB used and 1.1 TB free |

The GPU hardware description is recorded from the currently known workstation information. NVIDIA drivers, CUDA, `nvcc`, firmware, GPU settings, and GPU power configuration must remain untouched unless the user gives explicit approval.

## Final Storage Architecture

- Primary active project root: `~/resource_aware_exploration/` on the NVMe.
- Intended secondary bulk-data root: `/media/holetown/F0FD-3C17/Research-SAFiR/`.
- Read-only path check on 2026-08-26: the mount point existed as a directory, but `Research-SAFiR/` did not exist. No exact-path file, directory, or symlink conflict was found.
- `Research-SAFiR/` was not created. Creating it or any child directory on the HDD requires explicit user approval.
- The existing FAT32 filesystem is final and must not be reformatted, repartitioned, converted, repaired, or otherwise modified at the filesystem/partition level.
- Existing unrelated HDD data must not be deleted, moved, renamed, or modified.
- No storage symlink has been created.
- Files written there in a future approved task must remain below approximately 4 GB each.

See [`DATA_MANAGEMENT.md`](DATA_MANAGEMENT.md) for the intended directory hierarchy and required splitting, segmentation, and chunking policy.

## Software Baseline

The read-only environment audit in [`environment_audit.md`](environment_audit.md) recorded:

- Ubuntu 22.04.5 LTS
- ROS 2 Humble under `/opt/ros/humble`
- colcon and rosdep
- Nav2 1.1.20
- SLAM Toolbox 2.6.10
- Clearpath ROS packages
- Gazebo Fortress 6.18.0 and `ros_gz` 0.244.25

## Repository ROS 2 Workspace Baseline

The repository-local workspace at `~/resource_aware_exploration/ros2_ws` was validated on 2026-08-26 at 12:44:29 EDT (16:44:29 UTC), at Git commit `be4c7a6973f164ef05c2bc840db0d38de815054e`.

| Item | Result |
|---|---|
| Build shell | **PASS** — isolated `env -i` Bash with `--noprofile --norc`; only `/opt/ros/humble/setup.bash` sourced |
| Environment | **PASS** — ROS 2 Humble, `/opt/ros/humble/bin/ros2`, `/usr/bin/colcon`, Python 3.10.12 at `/usr/bin/python3`; no Conda, `ros2_env`, Project-Zero, or other workspace prefix |
| Source structure | **PASS** — `ros2_ws/src/` exists and is empty; no malformed candidate package, missing descriptor, or duplicate package name was found |
| Packages discovered/built | 0 / 0; no project ROS package exists yet |
| Build command | `colcon build --symlink-install` |
| Build result | **PASS** — exit code 0; `Summary: 0 packages finished [0.11s]` |
| Generated state | `ros2_ws/build/`, `ros2_ws/install/`, and `ros2_ws/log/` exist; the install prefix contains the generated setup scripts |
| Overlay chain | **PASS** — `install/setup.bash` chains `/opt/ros/humble` and then the local prefix; after sourcing, `COLCON_PREFIX_PATH` starts with the local install and `AMENT_PREFIX_PATH` remains `/opt/ros/humble`, as expected for an empty workspace |
| Package discovery after sourcing | 437 packaged underlay packages before and after; 0 added and 0 removed by the empty local overlay |
| Build diagnostics | 0 colcon warnings, errors, or failures; one non-blocking DEBUG message reported that desktop notification initialization was unavailable in the display-less shell |

This result validates workspace initialization, the colcon invocation, and the generated empty-prefix setup chain. It does not validate compilation, tests, symlink behavior for package files, or per-package prefix resolution because no local package was present.

## Clearpath Jackal Simulator Baseline

The Phase 1 no-motion simulator smoke test completed on 2026-08-26 using only the packaged Humble installation under `/opt/ros/humble`.

| Item | Result |
|---|---|
| Environment | **PASS** — isolated Bash environment; only `/opt/ros/humble/setup.bash` sourced; ROS domain 97 restricted to localhost |
| Clearpath source | **PASS** — `clearpath_gz` and `clearpath_simulator` version 1.3.3 from `/opt/ros/humble` |
| Simulator | **PASS** — Gazebo Fortress 6.18.0; runtime command forced major version 6 |
| Robot setup | **PASS** — `/etc/clearpath/robot.yaml`; Jackal J100; namespace `j100_0000`; warehouse world |
| Spawn | **PASS** — `j100_0000/robot` created and listed in Fortress |
| Core interfaces | **PASS** — `/clock`, namespaced TF, raw/filtered odometry, LiDAR, IMU, GPS, and `ros_gz` bridges produced runtime evidence |
| Camera | **NOT CONFIGURED** — the selected `/etc/clearpath/robot.yaml` does not declare a camera |
| Shutdown | **PASS** — foreground launch stopped with Ctrl-C; no known task-owned PID or process-group member remained |

The launch used `generate:=false`; the combined `/etc/clearpath` file-content digest matched before and after the run. Nav2, SLAM, physical robots, and motion commands were not used. Full evidence and warnings are in [`environment_audit.md`](environment_audit.md), and the run entry is in [`EXPERIMENT_LOG.md`](EXPERIMENT_LOG.md).

## No-Motion SLAM Toolbox Baseline

The bounded SLAM Toolbox pipeline validation completed on 2026-08-26 using the packaged asynchronous mapper with the verified simulated J100. The valid simulator run was active from 16:58:02 to approximately 17:07:12 UTC; SLAM was active from 17:04:05 to approximately 17:06:43 UTC. The longer-than-planned 158-second SLAM interval is documented as a deviation from the requested approximate 30–60 seconds.

| Item | Result |
|---|---|
| Environment | **PASS** — isolated Humble plus `ros2_ws/install`; localhost-only domain 98; no Conda, `ros2_env`, Project-Zero, or other workspace overlay |
| Simulation | **PASS** — Clearpath 1.3.3, Fortress 6.18.0, `/etc/clearpath/robot.yaml`, J100 `j100-0000`, namespace `j100_0000`, packaged `warehouse` world |
| SLAM package/configuration | **PASS** — SLAM Toolbox 2.6.10; packaged `mapper_params_online_async.yaml`; no tuning file or installed configuration changed |
| Runtime interface overrides | `scan_topic=/j100_0000/sensors/lidar3d_0/scan`, `base_frame=base_link`, `odom_frame=odom`, `map_frame=map`, simulated time, and namespaced TF remaps |
| LaserScan | **PASS** — `sensor_msgs/msg/LaserScan`, frame `lidar3d_0_laser`, approximately 20 Hz; SLAM subscriber present; sensor registered successfully |
| Odometry | **PASS** — raw and filtered odometry present; filtered output approximately 50 Hz; SLAM consumed odometry through the `odom→base_link` TF chain |
| Pre-SLAM TF | **PASS** — `odom→base_link→chassis_link→default_mount→lidar3d_0_link→lidar3d_0_laser`; no competing `odom→base_link` edge stream observed in the bounded sample |
| Map | **PASS** — `/map` and `/map_metadata` from `/slam_toolbox`; two maps five simulated seconds apart used frame `map`, resolution 0.05 m, dimensions 599×503, and contained valid unknown/free/occupied values |
| SLAM TF | **PASS** — `map→odom` and `odom→base_link` were observed at approximately 50 Hz; the composed `map→lidar3d_0_laser` transform resolved |
| Runtime stability | **PASS** — SLAM remained alive, registered the scan, published maps and TF, and logged no fatal, extrapolation, or message-filter failure |
| Motion/Nav2 | **PASS** — no `cmd_vel`, goal, or other motion command was sent; Nav2 was not started |
| Shutdown | **PASS** — SLAM exited 0 before simulator shutdown; simulator launch exited 0; all recorded task processes disappeared and the task ROS graph became empty |

The SLAM log retained one non-blocking warning: the configured `min_laser_range` of 0.0 m is below this simulated LiDAR's 0.9 m minimum supported range. No parameter was tuned in this validation. Mapping coverage, localization accuracy, loop closure, map quality under motion, and navigation remain untested.

## Nav2 Bringup Preflight Finding

The bounded no-motion Nav2 task stopped at the required configuration-inspection gate on 2026-08-26. No simulator, SLAM, or Nav2 node was launched during this attempt.

| Item | Preflight result |
|---|---|
| Environment | **PASS** — isolated Humble plus `ros2_ws/install`; `nav2_bringup`, `clearpath_nav2_demos`, `clearpath_gz`, and `slam_toolbox` all resolved from `/opt/ros/humble`; no Conda, `ros2_env`, or Project-Zero path was present |
| Installed packages | Nav2 1.1.20 and `clearpath_nav2_demos` 1.0.0 |
| Available Clearpath launches | `localization.launch.py`, `nav2.launch.py`, and `slam.launch.py` |
| Selected platform profile | `/opt/ros/humble/share/clearpath_nav2_demos/config/j100/nav2.yaml` |
| Frame assumptions | `map`, `odom`, and `base_link`; these match the previously verified frame names |
| Local costmap | 5 m × 5 m rolling costmap, 0.06 m resolution, `odom` frame, J100 footprint, static/voxel/inflation layers |
| Global costmap | `map` frame, 0.06 m resolution, J100 footprint, static/obstacle/inflation layers |
| **Blocking LiDAR mismatch** | Both costmaps configure `sensors/lidar2d_0/scan`; the launcher remaps only to `/j100_0000/sensors/lidar2d_0/scan`. The selected robot declares only lidar3d and exposes `/j100_0000/sensors/lidar3d_0/scan` |
| Additional map interface issue | The packaged namespaced costmaps resolve their static-layer map input to `/j100_0000/map`; no packaged remap connects it to the previously verified SLAM publisher `/map` |
| Launch override support | The packaged launcher exposes only `use_sim_time` and `setup_path`; it has no scan-topic, map-topic, or parameter-file override argument |
| Gate result | **STOPPED AS REQUIRED** — the unchanged packaged J100 configuration cannot satisfy the LiDAR obstacle-input criterion |
| Safety | No navigation goal, `cmd_vel`, teleop command, physical-robot communication, or task ROS process occurred |

The nominal packaged command `ros2 launch clearpath_nav2_demos nav2.launch.py setup_path:=/etc/clearpath/ use_sim_time:=true` was inspected but deliberately not executed. Lifecycle states, costmap publication, obstacle contents, Nav2 actions, TF under Nav2, runtime stability, and runtime shutdown therefore remain untested rather than failed.

## Repository-Owned J100 Nav2 Compatibility Configuration (Static Gate)

The static incompatibility identified above was resolved in the repository on 2026-08-26 without modifying the installed Clearpath packages or `/etc/clearpath`. The new `ament_cmake` package is `ros2_ws/src/resource_aware_bringup`; Nav2, Gazebo, SLAM, and physical-robot interfaces were not started during its creation, validation, or build.

| Item | Static result |
|---|---|
| Upstream reference | Clearpath J100 `nav2.yaml`, SHA-256 `9f4393828df40c8d880114995a62666c65bd803be999577f43914a0f19b52007` |
| Owned configuration | `resource_aware_bringup/config/j100_nav2.yaml`; every parsed Clearpath parameter is preserved except the two scan-topic leaves below |
| Local costmap deviation | `voxel_layer.scan.topic`: `sensors/lidar2d_0/scan` → `sensors/lidar3d_0/scan` |
| Global costmap deviation | `obstacle_layer.scan.topic`: `sensors/lidar2d_0/scan` → `sensors/lidar3d_0/scan` |
| LiDAR launch remaps | Both costmap-scoped lidar3d scan names explicitly remap to `/j100_0000/sensors/lidar3d_0/scan` |
| Map launch remap | `/j100_0000/map` explicitly remaps to the verified SLAM output `/map`; `/map_metadata` requires no Humble StaticLayer remap |
| Namespace and TF | Default namespace `j100_0000`; frames remain `map`, `odom`, `base_link`, and scan-header frame `lidar3d_0_laser`; installed Nav2's `/tf→tf` and `/tf_static→tf_static` rules remain under the pushed namespace, resolving to `/j100_0000/tf` and `/j100_0000/tf_static` |
| Simulation time | Supported as a launch argument and defaults to `true` for the active Phase 1 simulation baseline; this is an intentional launch-level difference from the stock Clearpath default `false` |
| Static validation | **PASS** — duplicate-safe YAML parse; exact two-leaf semantic diff; Python AST/compile; XML and `catkin_pkg` manifest parse; CMake inspection; referenced-file and installed-dependency checks; banned-reference scan |
| Build | **PASS** — isolated Humble-only `colcon build --symlink-install`; one package finished, empty stderr |
| Installed prefix | **PASS** — `/home/holetown/resource_aware_exploration/ros2_ws/install/resource_aware_bringup` |
| Installed/configuration invariance | **PASS** — Clearpath demo tree, stock YAML/launcher, `/etc/clearpath` tree, and `robot.yaml` hashes matched before and after; `dpkg -V ros-humble-clearpath-nav2-demos` was silent |
| Runtime status at this static gate | **NOT RUN** — runtime validation was deliberately deferred; see the subsequent no-motion runtime section |

## Repository-Owned J100 Nav2 No-Motion Runtime Validation

The repository-owned compatibility launch completed a no-motion runtime validation on 2026-08-26 in the isolated Clearpath J100 Fortress and verified SLAM pipeline. All functional integration criteria passed. The result is `valid_with_deviations`: the Nav2 launch remained alive for 304.874 seconds and all required lifecycle nodes were active for approximately 301.080 seconds, exceeding the requested normal maximum of 90 seconds because command-wrapper/session-handoff latency and diagnostic-probe retries delayed evidence collection and shutdown. The stack remained stable, no navigation goal was sent, and no nonzero motion command was observed.

| Item | Runtime result |
|---|---|
| Run | `20260826T193427Z_jackal_nav2-no-motion_pre-b0_r01`; Git commit `4c05395f06b467d651fb57eca20122b258a3b17c`; namespace `j100_0000` |
| Environment | **PASS** — isolated ROS 2 Humble plus `ros2_ws/install`; ROS domain 100 restricted to localhost; no Conda, `ros2_env`, Project-Zero, or unrelated workspace prefix |
| Versions | Nav2 1.1.20; `resource_aware_bringup` 0.1.0; Clearpath 1.3.3; Gazebo Fortress 6.18.0 |
| Simulation and SLAM | **PASS** — the verified J100 simulation and SLAM pipeline reproduced before Nav2, including `/map`, `/map_metadata`, lidar3d LaserScan, odometry, and TF |
| Nav2 launch | **PASS** — `resource_aware_bringup/j100_nav2.launch.py` launched successfully and all managed nodes became active |
| Lifecycle nodes | **PASS** — `/j100_0000/{controller_server,smoother_server,planner_server,behavior_server,bt_navigator,waypoint_follower,velocity_smoother}` and both costmap child nodes were `active`; `/j100_0000/lifecycle_manager_navigation` remained present as the non-lifecycle manager node |
| Map compatibility | **PASS** — `/slam_toolbox` published root `/map`; both costmap child nodes had live transient-local subscriptions to `/map`; `/j100_0000/map` had no endpoints |
| LiDAR compatibility | **PASS** — the simulator bridge published `/j100_0000/sensors/lidar3d_0/scan`; SLAM and both costmap child nodes had live subscriptions |
| Local costmap | **PASS** — frame `odom`, 83×83 cells, 0.06 m resolution; 2,454 positive cells including 850 lethal cells in the sampled grid |
| Global costmap | **PASS** — frame `map`, 599×503 cells, 0.05 m resolution after the static layer resized to the incoming SLAM map; 3,358 positive cells including 1,768 lethal cells in the sampled grid |
| TF | **PASS** — live `map→odom→base_link` plus static `base_link→chassis_link→default_mount→lidar3d_0_link→lidar3d_0_laser` |
| Navigation actions | **PASS** — namespaced `NavigateToPose`, `ComputePathToPose`, and `FollowPath` interfaces were available; no action was invoked |
| Motion safety | **PASS** — a passive 438.554-second guard observed 20,691 zero-valued controller-output messages and one zero-valued `cmd_vel_nav` shutdown message, with no nonzero velocity event; maximum filtered-odometry displacement was 0.000005149 m against a 0.01 m limit |
| Runtime stability | **PASS WITH DURATION DEVIATION** — no Nav2 node crash, lifecycle regression, TF fault, or pre-shutdown Nav2-node warning/error occurred; the requested 90-second normal maximum was exceeded |
| Shutdown and invariance | **PASS** — Nav2, SLAM, and simulation stopped in order; recorded task processes disappeared, the isolated ROS graph became empty, and protected configuration hashes matched their pre-run values |

The run retained non-blocking simulator startup diagnostics, including the ERROR-level absent-joystick message plus IMU startup, the `ign_ros2_control` rename, and controller-period warnings. SLAM logged its known minimum-range warning and two isolated scan-queue drops. Nav2 had no pre-shutdown node warning/error; its launch log retained the expected Ctrl-C interruption warning. Gazebo reported the expected SIGINT exit during controlled shutdown.

This validation establishes lifecycle management, runtime map/scan remapping, populated costmaps, TF connectivity, action-server availability, stability, stationarity, and cleanup without motion. It does not validate planning to a goal, controller behavior during motion, obstacle avoidance under motion, or successful autonomous navigation.

## Phase 1 — First Controlled Nav2 Motion Protocol

The static protocol for the **J100 short-distance autonomous navigation sanity test** was defined on 2026-08-26 and re-reviewed against the current repository configuration on 2026-08-28 in `EXPERIMENT_PROTOCOL.md`. The protocol covers one live-selected 1–2 m mostly straight goal in known free warehouse space, a 60-second monotonic-wall-clock timeout, exact logging roles and topic names, immediate-stop criteria, metrics, all 15 PASS criteria, five run classifications, and the required 21-step future execution order.

No runtime was executed during either static protocol review: Gazebo, SLAM, and Nav2 were not launched; no `NavigateToPose` goal or `cmd_vel` was sent; no experiment-log entry was added; and no GPU, physical robot, package, or storage operation occurred.

The safety-limit review found a blocking conflict:

| Item | Static finding |
|---|---|
| Current DWB limits | 1.0 m/s maximum linear velocity, 4.0 rad/s maximum angular candidate velocity, and 10.0-unit x/yaw acceleration and deceleration magnitudes |
| Current velocity-smoother limits | 1.0 m/s linear, 1.0 rad/s angular, and 10.0-unit x/yaw acceleration and deceleration magnitudes |
| Statically inferred end-to-end FollowPath bounds | Approximately 1.0 m/s linear, 1.0 rad/s angular, 2.0 m/s² linear acceleration, and 4.0 rad/s² angular acceleration after the generated platform controller |
| Review outcome | **NOT READY FOR MOTION** — the current speed bounds exceed the requested 0.15–0.30 m/s and 0.3–0.5 rad/s first-test review ranges |
| Proposed only; not applied | 0.25 m/s linear, 0.40 rad/s angular, 0.50 m/s² linear acceleration/deceleration, 0.50 rad/s² angular acceleration/deceleration, and no reverse command |

The checked-in YAML remains unchanged. Execution is blocked until the user explicitly decides whether a separately reviewed temporary safety profile is permitted despite the first-run no-tuning constraint. The exact live planner/action topic endpoints and the independent timeout/abort monitor must also pass pre-goal validation in a later authorized runtime task.

## Phase 1 Progress

- [x] Create the initial repository layout.
- [x] Audit the workstation without changing system configuration.
- [x] Establish the project planning, decision, experiment, data-management, and research-review documents.
- [x] Record the final NVMe/FAT32 bulk-storage architecture without modifying the secondary disk.
- [x] Validate a clean ROS 2 shell without inherited Project-Zero overlays.
- [x] Select and document Gazebo Fortress as the packaged Humble baseline.
- [x] Initialize the repository-local ROS 2 workspace and validate an empty colcon build (0 packages).
- [x] Inspect and select the Jackal simulation configuration.
- [ ] Inspect the Husky configuration if Husky is selected for a later baseline.
- [x] Run the no-motion Clearpath Jackal simulator smoke test.
- [x] Verify simulated TF, odometry, LiDAR, IMU, and GPS; record camera as not configured.
- [x] Validate the bounded no-motion SLAM Toolbox scan, map, and TF pipeline.
- [x] Resolve the packaged J100 Nav2 lidar/map interface mismatch with a statically validated repository-owned package.
- [x] Validate repository-owned J100 Nav2 lifecycle, map/scan, costmap, TF, and action interfaces without motion.
- [x] Define and statically review the first controlled-motion Nav2 simulation protocol.
- [ ] Verify Nav2 autonomous navigation in simulation.
- [ ] Implement and validate the Phase 1 resource monitor.
- [x] Record the reproducible simulator smoke test.
- [x] Record the reproducible no-motion Nav2 runtime compatibility experiment.
- [ ] Record a reproducible controlled-motion Nav2 baseline experiment.

## Known Risks and Open Items

- The inherited IDE/Codex shell still contains Project-Zero overlays, Conda, and `ros2_env`; all baseline commands must continue to use the validated isolated Humble-only environment.
- Gazebo Fortress and Harmonic remain installed together. The packaged Humble/Clearpath baseline is now explicitly Fortress, and Harmonic must not be selected for it.
- The smoke test produced non-blocking warnings for the absent `/dev/input/ps4` joystick, GUI/QML and EGL initialization, an `ign_ros2_control` rename, controller-period mismatch, transient IMU initialization, and repeated `Unknown message type [8]` messages. Required interfaces nevertheless remained available; these warnings must be retained for later regression comparison.
- The root filesystem was 80% used at the last audit despite having approximately 371 GB free.
- The intended `Research-SAFiR/` bulk-data root does not yet exist and must not be created without explicit approval.
- FAT32 limits individual files to approximately 4 GB, requiring future ROS bag splitting, camera segmentation, point-cloud chunking, and bounded generated/model artifacts.
- The secondary disk contains unrelated data that must remain untouched.
- GPU runtime status is outside the current authorized scope.
- The workspace now contains and successfully builds `resource_aware_bringup`; no package-level automated test suite exists yet.
- Neither the stock SLAM Toolbox launch nor the packaged Clearpath J100 SLAM demo matches this lidar3d-only namespaced configuration without runtime interface overrides; no project-owned SLAM configuration exists yet.
- The no-motion SLAM map validates connectivity only. Mapping performance, localization accuracy, loop closure, and motion behavior remain unknown.
- The installed `clearpath_nav2_demos` 1.0.0 J100 profile remains incompatible unchanged. The repository-owned package has demonstrated its lidar/map remaps and Nav2 interfaces at no-motion runtime, but planning and controller behavior under a goal remain untested.
- The no-motion Nav2 launch stayed active for approximately 301 seconds after lifecycle activation, exceeding the requested 90-second normal maximum because tool-wrapper/session-handoff latency and diagnostic-probe retries delayed evidence collection and shutdown. Functional evidence remains valid, but the timing overrun is a recorded procedural deviation.
- `j100_nav2.launch.py` is deliberately J100-specific and accepts an explicit namespace instead of deriving a platform and namespace from `/etc/clearpath`; using it for a different model or namespace without review is unsupported.
- The compatibility launch defaults `use_sim_time` to `true` for Phase 1 simulation. A later non-simulation use would need an explicit `use_sim_time:=false` and a separate safety review.
- The current 1.0 m/s linear and effective 1.0 rad/s angular FollowPath caps are too aggressive for the first controlled-motion review range. No motion run is authorized until the no-tuning/safety-profile conflict is explicitly resolved.
- The default Nav2 behavior tree includes backup and spin recoveries; the first-motion protocol treats their activation as an abort condition, but the monitoring/abort mechanism has not yet been implemented or tested.
- `/j100_0000/plan` and hidden NavigateToPose feedback/status names are statically resolved installed interfaces but were not exercised in the stationary run. Their exact live names and types remain a mandatory pre-goal logging gate.
- Minimum obstacle clearance is not published directly and may require offline scan/TF/footprint derivation. The simulated LaserScan has a 0.9 m minimum supported range, so close-clearance derivation needs separate validation and must be reported as unavailable if it cannot be made reliable.

## Next Action

Obtain explicit approval to create and statically validate a separate repository-owned conservative first-test safety profile; do not launch the experiment.

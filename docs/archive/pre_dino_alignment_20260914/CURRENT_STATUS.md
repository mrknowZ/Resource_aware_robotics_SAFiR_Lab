# Current Status

Last updated: 2026-09-02

## Current Phase

**Phase 1: Baseline Navigation**

P1-B run `20260831T182123Z_j100_warehouse_p1b_r01` executed exactly one live-map-selected 1.0 m NavigateToPose goal on 2026-08-31. The complete visible pre-motion gate passed, the goal was accepted and returned `SUCCEEDED` in 3.361 seconds, command velocities remained inside the approved envelope, no recovery/TF/lifecycle/corridor failure occurred, and the robot stopped. The watchdog then latched `COMMAND_STOP_TIMEOUT` because its old stop contract treated the terminal status as a simultaneous hard-zero boundary across the asynchronous command chain. Under the preregistered classification precedence, P1-B r01 is **`aborted_for_safety`**, so P1-B has not passed and P1-C is blocked. The stop contract is now stage-aware and statically validated, but no runtime revalidation was executed; the r01 result and both gate states therefore remain unchanged. All physical-robot work remains blocked pending its later approved gates. Later ML, aerial-feature, HERCULES, and reinforcement-learning work has not started.

## Cesium for Unreal — Linux setup (scoped, UE5/HERCULES side)

Validate Cesium for Unreal on a small area toward a geo-registered Sherbrooke
off-road environment. Plan: `docs/CESIUM_SETUP_PLAN.md`. Does not change phase status.

- 2026-09-10 — Step 1 (plan) approved. Finding: no HERCULES-upstream Cesium Linux
  fix exists; Cesium v2.11.1 is already installed and already streaming Google 3D
  Tiles in `Blocks.uproject`.
- 2026-09-10 — Step 2 (verify) done: headless load check PASS — CesiumForUnreal
  mounts + both modules load + runtime initializes, zero Cesium errors on Linux
  UE 5.2.1. Nothing to build/fix. Startup map is `/Game/CityMap` (problematic);
  crash history is Vulkan GPU-contention, not plugin-related.
- 2026-09-10 — Step 3 (smoke test) done: headless PASS. Google Photorealistic 3D
  Tiles stream + render at Université de Sherbrooke; geo-registration visually
  confirmed against the campus + Mont-Bellevue; ~119 fps offscreen; no crashes.
  Screenshots in `docs/diagrams/cesium_step3/`.
- 2026-09-11 — Step 4 (coexistence) done: CONFLICT FOUND, stopped per guardrail.
  On CityMap, Husky1 spawns 500+ m below world origin (embedded in tile
  geometry, visually confirmed via camera grab), Drone1 ~25 m below. Not a
  plugin conflict (both load/run together fine) — a vehicle-spawn/georeference
  coordinate mismatch on CityMap with the current settings.json. Reproduced
  twice; no crash. Awaiting user direction before any fix; Step 5 (report +
  geofence decision) can proceed on Steps 1-3 regardless.
- 2026-09-11 — Step 4 follow-up: fixed the georeference-height root cause
  (`calibrate_citymap_spawn.py` -> `/Game/CityMapCalibrated`, original CityMap
  untouched). Drone1 now correctly positioned (real street-level Cesium
  imagery in its camera). Husky1 improved (596m -> 297m underground) but still
  broken -- drive test showed chaotic falling/tumbling (wild oscillating
  speed, XY drift), matching the separate, already-documented CPHusky Chaos
  physics instability, not a coordinate problem. Stopped here to check in
  rather than keep digging into vehicle physics.

## HERCULES UAV–UGV Data-Collection Pilot (scoped stretch goal)

Automated synchronized UAV-UGV capture mirroring Fortin et al. (arXiv:2409.18253).
Does not change the official phase status. Plan: `docs/HERCULES_PILOT_PLAN.md`.

- 2026-09-10 — Step 1 (plan) approved with 7 locked decisions.
- 2026-09-10 — Step A done: `ml/terrain_costs/labels.py` (sim-agnostic Mz/Momega,
  numpy-only Welch, `alpha` always a parameter, scipy-swappable backend); 23/23
  synthetic unit tests pass.
- 2026-09-10 — Step B (config) done: `pilot_leader_follower.json` (Husky IMU +
  RGB, Drone nadir RGB, SteppableClock); launch wrappers now use that one file.
  SteppableClock confirmed a no-op (Hero mode already defaults to it). Manual
  WASD teleop smoke test pending user run.

## Mandatory Phase Validation Rule

Every major phase must proceed in this order:

1. simulation or offline validation;
2. real Jackal stationary validation;
3. controlled real Jackal short-motion test;
4. the phase experiment;
5. simulation-versus-real comparison;
6. documented PASS and phase freeze; and
7. the next phase.

A phase is not complete until its real-Jackal validation passes. A simulation-only technical result is necessary evidence, not a phase-completion decision.

## Phase 1 Gate Sequence

| Step | Gate | Current status |
|---|---|---|
| P1-A | Stationary simulation preflight | **PASS — r04 proved visible stationary operation, fresh map/TF/LiDAR/costmaps, nine ACTIVE lifecycle nodes, watchdog `READY`, 60 seconds of zero commands, normal watchdog code-0 teardown, and a clear final graph.** |
| P1-B | One controlled 1–2 m simulation Nav2 test | **NOT PASSED — r01 completed one 1.0 m goal with Nav2 `SUCCEEDED`, then watchdog `COMMAND_STOP_TIMEOUT`; classified `aborted_for_safety`. The complete stage-aware static fix passes, but runtime revalidation is pending.** |
| P1-C | Longer simulation navigation | Not started |
| P1-D | Map save/reload and repeatability | Not started |
| P1-E | Real Jackal stationary validation | Not started |
| P1-F | Real Jackal controlled 1–2 m test | Not started |
| P1-G | Several short real navigation trials (Phase 1 experiment) | Not started |
| P1-H | Simulation-versus-real comparison | Not started |
| Freeze | Phase 1 PASS/freeze | Not eligible |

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

The static protocol for the **J100 short-distance autonomous navigation sanity test** was defined on 2026-08-26 and extended on 2026-08-28 in `EXPERIMENT_PROTOCOL.md`. It covers one live-selected 1–2 m mostly straight goal in known free warehouse space, a 60-second monotonic-wall-clock timeout, exact logging roles and topic names, immediate-stop criteria, metrics, all 15 PASS criteria, five run classifications, mandatory visible Gazebo/RViz supervision, and the required 26-step future execution order.

A separate first-test implementation now exists without changing the normal `j100_nav2.yaml` or `j100_nav2.launch.py`:

| Item | Static result |
|---|---|
| Conservative profile | **PASS** — dedicated `j100_nav2_first_motion.yaml`; 0.25 m/s forward, 0.40 rad/s yaw, 0.50 m/s² linear and 0.50 rad/s² angular acceleration/deceleration, zero reverse x output from the smoother |
| Recovery behavior | **PASS** — behavior server loads `wait` only; both exposed navigation action servers receive repository no-recovery trees, and NavigateThroughPoses remains prohibited and watchdog-canceled |
| Watchdog design | **PASS** — standalone simulation-only node monitors two odometry streams, five command-chain stages, both navigation action statuses, advancing simulation clock, required graph endpoints, and nine Nav2 lifecycle services using steady wall time; it has no motion publisher or navigation-goal client |
| Abort response | **PASS (STATIC)** — latch event, cancel both navigation action families, request Nav2 lifecycle pause, inspect responses/timeouts, continue monitoring, verify post-stop command and odometry settling, and exit only after both control responses and stop evidence are confirmed |
| RViz profile | **PASS (STATIC)** — RobotModel, TF, lidar3d LaserScan, root map, local/global costmaps, and plan; no goal-submission tool or Navigation 2 panel |
| Launch policy | **PASS (STATIC)** — dedicated simulation launch fixes `use_sim_time=true`, accepts only `j100_0000`, requires `ROS_LOCALHOST_ONLY=1`, resolves the repository no-recovery BT at launch time, and leaves the normal launch unchanged |
| Command/controller hardening | **PASS (STATIC, subsequently runtime-validated)** — the first-motion simulator wrapper quarantines the Gazebo command bridge and marker/joy/RC sources, the Nav2 launch isolates behavior-server output, and a repository controller profile enables 0.25 m/s, 0.40 rad/s, and 0.50 acceleration limits; P1-A and P1-B later exercised the protected chain |
| Syntax and contract checks | **PASS** — Python/AST, ROS YAML, RViz YAML, package XML, two no-recovery BT XML files, exact 16-leaf profile diff, launch-time BT rewrites, launch imports/arguments, no Project-Zero path, and no installed-system write |
| Dependencies | **PASS** — `rosdep check --from-paths src --ignore-src` reported all system dependencies satisfied; nothing was installed |
| Build | **PASS** — clean Humble `colcon build --symlink-install`; 1 package finished |
| Installed-file invariance | **PASS** — recorded hashes for the inspected `/opt/ros/humble` and `/etc/clearpath` references were unchanged, and the normal repository configuration files have no diff |

At the implementation gate, no runtime was executed. The subsequent P1-A stationary preflight on 2026-08-28 loaded this profile and demonstrated Nav2 lifecycle activation, both costmaps, visible RViz, and watchdog `READY` state without a goal or intentional velocity. That runtime result is recorded below and does not authorize P1-B.

## P1-A — Stationary Simulation Preflight

Run `20260828T181040Z_j100_p1a-stationary-preflight_r01` completed on 2026-08-28 in isolated ROS domain 101 with `ROS_LOCALHOST_ONLY=1`. Gazebo and RViz were rendered on the visible desktop with `LIBGL_ALWAYS_SOFTWARE=1`; no GPU query, CUDA command, physical-robot interface, navigation goal, teleop input, or intentional velocity command was used.

**P1-A result: FAIL.** The stationary runtime components passed, but command-source isolation did not and repeated `/map` freshness was not established.

| Item | P1-A evidence |
|---|---|
| Gazebo | **PASS** — Fortress 6.18.0 warehouse GUI was visibly mapped; the J100 was present and remained stationary throughout watchdog monitoring |
| RViz | **PASS** — repository Phase 1 configuration was visibly mapped with Global Status `Ok`, SLAM map, local/global costmaps, robot model, TF, and lidar scan rendered |
| SLAM / TF | **PASS WITH MAP-FRESHNESS UNKNOWN** — `/map` was available at 599×503 and 0.05 m; lidar scan was approximately 20 Hz; `map→odom→base_link` resolved continuously. A separate 12-second rate probe received no new `/map` sample, so the protocol's freshness bound was not established. |
| Nav2 | **PASS** — all seven managed servers plus both costmap child nodes returned lifecycle state `active`; local costmap was 83×83 at 0.06 m and approximately 1.667 Hz; global costmap was 599×503 at 0.05 m and approximately 0.5 Hz |
| Conservative profile | **PASS** — live controller limits were 0.25 m/s and 0.40 rad/s; controller acceleration/deceleration magnitudes were 0.50; the live velocity smoother matched those bounds |
| Watchdog | **PASS** — emitted `READY` approximately 6.24 seconds after initialization, after its required five-second stationarity window, with 0.25 m/s, 0.40 rad/s, and 60 s configured limits; no abort event occurred before it was stopped first |
| Stationarity | **PASS** — throughout watchdog monitoring, sampled odometry and command values stayed below its pre-goal thresholds. Raw start/end displacement was approximately `3.1e-15` m and yaw change approximately `9.0e-16` rad; filtered displacement was approximately `4.96e-7` m and yaw change approximately `8.9e-16` rad; sampled controller output was exactly zero. |
| Motion interfaces | **PASS** — no nonempty or active navigation-goal UUID was observed, no intentional `cmd_vel` or teleop input was used, and no physical robot command was sent |
| Shutdown | **PASS WITH DIAGNOSTIC** — watchdog, RViz, Nav2, SLAM, and Gazebo stopped in the required order; the isolated graph was empty. Nav2 and RViz exited cleanly; the watchdog child reported the expected SIGINT/`KeyboardInterrupt` diagnostic during Ctrl-C teardown. |

The live command chain was:

```text
/j100_0000/controller_server
  -> /j100_0000/cmd_vel_nav
  -> /j100_0000/velocity_smoother
  -> /j100_0000/cmd_vel
  -> /j100_0000/twist_mux (external priority 1)
  -> /j100_0000/platform/cmd_vel_unstamped
  -> /j100_0000/platform_velocity_controller
  -> simulated J100 wheels

/j100_0000/platform_velocity_controller
  -> /j100_0000/platform_velocity_controller/cmd_vel_out
     (controller output-command telemetry from the `publish_limited_velocity`
      interface; no controller limits were enforced; not an actuator hop)
```

Live endpoint inventory:

| Topic | Publishers | Subscribers / role |
|---|---|---|
| `/j100_0000/cmd_vel_nav` | 1: `controller_server` | 2: `velocity_smoother`, watchdog |
| `/j100_0000/cmd_vel` | 3: `velocity_smoother`, wait-only `behavior_server`, `cmd_vel_bridge` | 2: `twist_mux`, watchdog |
| `/j100_0000/platform/cmd_vel_unstamped` | 1: `twist_mux` | 2: platform controller, watchdog |
| `/j100_0000/platform_velocity_controller/cmd_vel_out` | 1: platform controller | 1: watchdog; telemetry |
| `/j100_0000/platform/cmd_vel` | 0 | 2: `cmd_vel_bridge`, watchdog |
| `/j100_0000/twist_marker_server/cmd_vel` | 1: `twist_server_node` (`Twist`) | 1: `twist_mux`; priority 8 |
| `/j100_0000/joy_teleop/cmd_vel` | 1: `teleop_twist_joy_node` (`TwistStamped`); no joystick messages because `/dev/input/ps4` was unavailable | 1: `twist_mux` (`Twist`); types were incompatible in this run; priority 10 |
| `/j100_0000/rc_teleop/cmd_vel` | 0 | 1: `twist_mux`; priority 12 |

The safety gate failed for these live competing or bypass paths:

- `/j100_0000/cmd_vel` had three publishers: the velocity smoother, the wait-only behavior server, and `cmd_vel_bridge`. The bridge republishes Gazebo Transport `/j100_0000/cmd_vel`, which is owned by the visible Gazebo Teleop panel and is independent of Nav2's conservative smoother.
- The Gazebo Teleop panel exposed forward 1.00 m/s and yaw 0.50 rad/s maxima, above the first-test Nav2 limits. It emitted no message during the passive observation, but remained an immediately available command source.
- `/j100_0000/twist_marker_server/cmd_vel` had a compatible publisher and enters `twist_mux` at priority 8, above the Nav2/external input's priority 1. The configured joy and RC mux inputs have priorities 10 and 12; RC had no publisher, while the live joy publisher used `TwistStamped` against the mux's `Twist` subscription.
- `/j100_0000/platform/cmd_vel` had no publisher, but `cmd_vel_bridge` subscribed to it and targeted Gazebo model command topic `/model/j100_0000/robot/cmd_vel` outside the mux and ROS platform-controller path. Its actuation effect on this `ign_ros2_control` model was not exercised, so it is recorded as a dormant bypass candidate rather than proven model motion.
- The platform controller's `has_velocity_limits` and `has_acceleration_limits` flags were false. Its stored 2.0 m/s and 4.0 rad/s maxima were therefore not enforcing the conservative Nav2 envelope.

The watchdog observes the downstream effects of these paths, but detection and cancellation occur after a command can be delivered; it is not a preventive command-source interlock. P1-B is not ready.

After this failed run, a repository-owned static revision added preventive command isolation and controller-side limit enforcement for the first-motion simulator profile. At that point the revision had build/static evidence only and did not change the historical P1-A result. The required no-motion runtime rerun is recorded below.

Nonblocking diagnostics retained for regression comparison were the missing `/dev/input/ps4` joystick, the known SLAM 0.0 m configured versus 0.9 m supported minimum-range warning, four SLAM scan-queue drops, one RViz old-transform scan drop, one local-costmap and two global-costmap old-transform scan drops, the watchdog Ctrl-C `KeyboardInterrupt`, and Gazebo's expected child exit `-2` during controlled SIGINT shutdown. None coincided with motion, lifecycle regression, lost costmap publication, or an uncleared task graph.

## P1-A Rerun — Final Stationary Preflight

Run `20260831T030341Z_j100_p1a-stationary-preflight_r02` used clean ROS 2 Humble plus the repository overlay in localhost-only domain 102. No goal, intentional velocity, teleop input, physical-robot command, GPU query, CUDA command, package change, or storage change occurred.

**P1-A result: FAIL.** The first-motion runtime and stationarity evidence passed, including the previously blocking command graph and `/map` freshness checks. The gate remains failed only because the watchdog child raised `ValueError: list.remove(x): x not in list` and reported exit code 1 during requested Ctrl-C cleanup.

| Item | Rerun evidence |
|---|---|
| Gazebo / RViz | **PASS** — both GUIs were captured side by side; the J100 was visible in the warehouse and RViz Global Status was `Ok` with RobotModel, TF, lidar3d scan, map, both costmaps, and enabled plan display |
| SLAM / map / TF | **PASS** — two independent reliable transient-local probes each received a retained map plus a strictly newer map from the sole `slam_toolbox` publisher; final refresh gap 0.804 s and map age 0.171 s; repeated `map→odom→base_link` transforms resolved |
| Nav2 / costmaps / LiDAR | **PASS** — all nine required lifecycle nodes were `active`; scan approximately 20.0 Hz; local costmap 83×83 at 0.06 m and 1.667 Hz; global costmap 599×503 at 0.05 m and approximately 0.667 Hz |
| Runtime limits | **PASS** — DWB and velocity smoother loaded 0.25 m/s, 0.40 rad/s, and ±0.50 acceleration/deceleration; platform-controller velocity and acceleration enforcement flags were true with the same envelope |
| Recovery restrictions | **PASS** — `behavior_plugins=['wait']`; spin, backup, drive-on-heading, and assisted-teleop actions were absent; both BT parameters resolved to repository no-recovery trees; behavior output had no subscriber |
| Command isolation | **PASS** — `/cmd_vel` had only `velocity_smoother`; isolated Gazebo, marker, joy, behavior, and direct-model endpoints had no actuator connection; `/platform/cmd_vel` had no publisher |
| Interfaces | **PASS** — NavigateToPose, ComputePathToPose, and FollowPath each had one server and were not invoked |
| Watchdog monitoring | **PASS** — reached `READY`, retained only the `READY` event, detected all nine lifecycle states, and produced no false abort during the 60-second sample |
| Stationarity | **PASS** — 2,778 downstream limited-command samples were exactly zero; raw displacement `1.36e-16` m; filtered displacement `1.28e-6` m; no nonempty goal status was observed |
| Shutdown | **FAIL** — requested order was preserved and the final isolated graph was empty, but the watchdog child exited 1 from duplicate subscription-list cleanup; RViz, Nav2, SLAM, and the simulator launcher otherwise stopped successfully |

The rerun is `valid_with_deviations`: its stationary safety evidence is complete and interpretable, but a clean-shutdown gate cannot pass while the watchdog reports an unhandled teardown exception. P1-B remains blocked; this task did not repair the defect or execute motion.

### Post-r02 Watchdog Cleanup Remediation — Static Only

On 2026-08-31, the watchdog cleanup defect was corrected without changing its monitoring thresholds, timeout, lifecycle checks, publishers, service actions, or robot-control behavior. The root cause was application code overwriting rclpy's private `_subscriptions` ownership list and then manually appending each result of `create_subscription()`, even though rclpy had already registered it. That discarded the pre-existing simulated-time subscription from node ownership and duplicated each watchdog subscription for teardown.

The watchdog now leaves subscription ownership exclusively with rclpy, guards `destroy_node()` so repeated cleanup calls destroy the node only once, treats both `KeyboardInterrupt` and `ExternalShutdownException` as normal shutdown paths, and uses idempotent context shutdown. The updated source SHA-256 is `f4de4c38b9b1fbeee07216102b371c7a4101ae9e4089c5abbc4a82cdc5bc9e57`.

Static validation passed in a clean ROS 2 Humble environment: Python compilation, `ament_flake8`, six focused cleanup tests, `colcon build --symlink-install --packages-select resource_aware_bringup`, and package-integrated `colcon test` all succeeded. The tests cover unique rclpy ownership and normal cleanup, cleanup called twice, `KeyboardInterrupt`, context-driven external shutdown, node cleanup after context shutdown, and node destruction after one subscription was already removed. An AST safety check still found exactly one `std_msgs/msg/String` event publisher, no navigation action client, no private subscription-registry write, and no velocity publisher.

No Gazebo, RViz, Nav2, SLAM, navigation goal, velocity publication, teleop, or physical-robot interaction occurred. This is not runtime shutdown evidence: the r02 record and classification remain unchanged, P1-A remains **FAIL**, and P1-B remains blocked until a stationary rerun proves a clean watchdog exit under the full launch stack.

### P1-A Watchdog Shutdown Revalidation — r03

Run `20260831T051823Z_j100_p1a-watchdog-shutdown_r03` used a clean Humble shell plus only the repository overlay in localhost-only domain 103. The valid stack used the warehouse simulator, software-rendered visible Gazebo/RViz, the verified SLAM pipeline, the first-motion Nav2 profile, and the corrected watchdog. No `NavigateToPose`, teleop, intentional `cmd_vel`, physical-robot interaction, GPU/CUDA command, package change, or storage change occurred.

**P1-A result: FAIL (`infrastructure_failure`).** Independent pre-watchdog probes found all nine required Nav2 lifecycle nodes active. The watchdog nevertheless kept `lifecycle_ready=false`, never emitted `READY`, and triggered its 20-second initialization timeout. Its configured abort path issued cancel-all requests and a lifecycle pause; no goal existed and no command velocity became nonzero.

| Item | r03 evidence |
|---|---|
| Gazebo / RViz | **PASS** — both windows were visible side by side; the warehouse J100 and required RobotModel, TF, lidar3d scan, map, local/global costmaps, and enabled plan display were visible |
| Robot stationary | **PASS** — no visual movement; repeated `map→base_link` samples remained identity and the sampled platform-controller limited output was exactly zero |
| SLAM / map / TF / LiDAR | **PASS** — the QoS-correct map probe received retained plus newer maps from the sole `slam_toolbox` publisher; TF resolved repeatedly; lidar ran at approximately 20.0 Hz |
| Nav2 / costmaps | **PASS before watchdog abort** — all nine required lifecycle nodes returned `active [3]`; local costmap ran at approximately 1.667 Hz and global costmap at approximately 0.667 Hz |
| Runtime limits / recovery | **PASS** — DWB, velocity smoother, and platform controller reported 0.25 m/s linear, 0.40 rad/s angular, and ±0.50 m/s² or rad/s²; controller enforcement flags were true and `behavior_plugins=['wait']` |
| Command chain | **PASS** — the sole intended graph was controller server → velocity smoother → twist mux → platform controller; no `/platform/cmd_vel` publisher existed |
| Watchdog runtime | **FAIL** — no `READY`; `INITIALIZATION_TIMEOUT` measured clock, odometry, services, and publishers ready but lifecycle readiness false, then invoked the safety-stop path |
| Watchdog shutdown | **FAIL** — the child exited its abort code 42 and the Ctrl-C launch pipeline returned 130, not normal code 0; no `ValueError`, `list.remove`, duplicate-subscription cleanup error, traceback, or `ExternalShutdownException` appeared |
| Final cleanup | **PASS for process/graph removal** — RViz, Nav2, SLAM, and simulator roots exited; no recorded task PID or GUI remained; domain 103 had no nodes and only `/parameter_events` and `/rosout` after the final CLI probe |

The required stop order was preserved after the false trigger. RViz, Nav2, and SLAM stopped normally; Gazebo's child retained the expected SIGINT `-2` status while its launch wrapper returned 0. Overall clean shutdown remains failed because the watchdog child did not exit normally. P1-B was not executed and remains blocked.

### Post-r03 Watchdog Lifecycle-Readiness Remediation — Static Only

The r03 namespace and expected-node configuration were correct. The watchdog queried exactly the nine lifecycle-managed nodes under `/j100_0000`: controller server, smoother server, planner server, behavior server, BT navigator, waypoint follower, velocity smoother, and both nested costmap nodes. `lifecycle_manager_navigation` was correctly excluded from `GetState` monitoring because it is a normal node and remains only the `manage_nodes` safety-stop service. `smoother_server` and `velocity_smoother` were correctly treated as distinct nodes.

The exact runtime failure was lost service-response delivery, followed by an application-level retry defect. Nav2 logs recorded response-delivery timeouts for `controller_server`, `local_costmap/local_costmap`, `planner_server`, and `global_costmap/global_costmap`. The watchdog stored each corresponding future and skipped it forever while it remained pending; it had no per-request deadline, detach, cancellation, or retry. Consequently those entries never acquired a fresh ACTIVE response and the aggregate Boolean stayed false until the existing 20-second monotonic initialization deadline.

The watchdog now uses a deterministic per-node helper with explicit `UNKNOWN`, `DISCOVERING`, `INACTIVE`, `ACTIVE`, and `ERROR` states. It derives canonical `/j100_0000/<relative-node>/get_state` services from the launch namespace, validates the exact nine-node set, permits temporary discovery/pending states only within the unchanged fail-safe deadline, expires a lost request after the existing two-second lifecycle freshness interval, detaches and cancels it explicitly, and retries at the existing bounded poll cadence. Responses are consumed by the polling state machine instead of executor-scheduled done callbacks, eliminating stale-callback ownership races. Status-transition logs and timeout/abort evidence now name every blocking node, service, status, response age, and error.

Safety semantics remain fail-safe: all nine nodes must provide a fresh `GetState` response with state ID 3 (`ACTIVE`); a valid non-ACTIVE response blocks readiness and still causes an immediate post-READY abort; an unavailable, failed, malformed, or perpetually delayed service cannot produce `READY`; the initialization deadline remains 20.0 seconds on monotonic wall time; lifecycle freshness remains 2.0 seconds; stationary qualification remains 5.0 seconds; motion thresholds and the 60.0-second goal timeout are unchanged. The helper does not query the lifecycle manager as a managed node and does not publish velocity or send a navigation goal.

Static validation passed in a clean ROS 2 Humble environment: Python compilation, YAML/launch parsing, package-wide `ament_flake8`, 15 deterministic lifecycle tests, all six existing cleanup tests, `colcon build --symlink-install --packages-select resource_aware_bringup`, and package-integrated `colcon test`/`colcon test-result` completed with zero errors or failures. Tests cover all ACTIVE, one INACTIVE, UNKNOWN, temporary discovery, delayed service appearance, canonical namespace and nested costmap resolution, manager exclusion, exact node-set validation, monotonic timeout boundary, the r03 lost-response expiry/detach/cancel/retry path, malformed and failed responses, retry recovery, stale ACTIVE state, exact blocker reporting, and cleanup regression behavior.

No Gazebo, RViz, SLAM, Nav2 runtime, navigation goal, velocity publication, teleop, or physical-robot interaction occurred. This correction is static evidence only: r03 remains `infrastructure_failure`, P1-A remains **FAIL**, and P1-B remains blocked until a stationary rerun demonstrates watchdog `READY` followed by a normal code-0 shutdown.

### P1-A Stationary Preflight — r04 PASS

Run `20260831T150113Z_j100_p1a-stationary-preflight_r04` used a clean `env -i` ROS 2 Humble shell plus only the repository overlay in localhost-only domain 104. Gazebo Fortress and RViz were visible together with the warehouse J100 in view. The required RobotModel, TF, lidar3d LaserScan, map, both costmaps, and enabled plan display rendered with RViz Global Status `Ok`. No navigation action, teleop input, intentional `cmd_vel`, physical-robot endpoint, GPU/CUDA command, package operation, or storage operation was used.

**P1-A result: PASS (`valid`).** The QoS-correct map probe passed both before and after watchdog observation, current `map→base_link` TF resolved, and a six-second passive sample received 121 scans, 11 local-costmap grids, and four global-costmap grids. Independent `GetState` queries returned state ID 3 (`active`) for controller server, smoother server, planner server, behavior server, BT navigator, waypoint follower, velocity smoother, local costmap, and global costmap both before watchdog launch and at the final live check.

The watchdog initially reported explicit `DISCOVERING`/pending diagnostics while lifecycle clients discovered their services. It recovered without a stuck future, logged `Lifecycle readiness: all nine required nodes ACTIVE`, and then logged `READY: the watchdog may now monitor exactly one NavigateToPose goal`. The retained event was exactly `READY` with the unchanged 0.25 m/s linear limit, 0.40 rad/s angular limit, five-second stationary qualification, and 60-second goal timeout. No `INITIALIZATION_TIMEOUT`, abort, lifecycle-stale condition, false trigger, or response lockup occurred.

The uninterrupted 60.002-second passive sample observed a 59.997-second advancing simulation clock, zero messages on idle upstream command stages, and 2,811 downstream platform-controller messages whose linear and angular values were all exactly zero. Raw odometry displacement was `1.46e-16 m`; filtered odometry displacement was `1.52e-6 m`, consistent with estimator numerical noise. No NavigateToPose goal status appeared, and the watchdog event history was exactly `[READY]`. The runtime parameter audit confirmed DWB limits of 0.25 m/s and 0.40 rad/s with ±0.50 linear/angular acceleration, matching velocity-smoother arrays and enabled platform-controller velocity/acceleration enforcement. The behavior server exposed only `wait`; no Spin, BackUp, DriveOnHeading, or AssistedTeleop action was present.

Shutdown followed the requested stages: watchdog, Nav2, SLAM, then RViz/Gazebo. The watchdog child logged `process has finished cleanly`, the launch session returned 0, and there was no `ValueError`, duplicate cleanup, `ExternalShutdownException`, traceback, or abort code. Nav2, SLAM, RViz, and the simulator launch returned 0; the Gazebo child retained its expected controlled-SIGINT `-2` status. All recorded roots stopped, the Gazebo/RViz windows closed, and domain 104 contained no nodes. P1-B was not executed and no motion capability was invoked.

## P1-B — First Controlled Simulation Motion

Run `20260831T182123Z_j100_warehouse_p1b_r01` used clean ROS 2 Humble plus the repository overlay in localhost-only domain 105. Gazebo and RViz were visible throughout the gate and motion. The live-map selector chose the shortest qualifying candidate: 1.0 m forward with effectively zero yaw change, an exactly free swept map footprint, clear live local/global costmap footprints, and at least 0.8 m mapped-obstacle clearance. Selection preceded acceptance by 262.260 simulation seconds, but the map remained byte-identical and the send gate revalidated current map/costmaps/TF/pose. An initial supervisor invocation failed closed on transient-local map discovery and sent no goal; the atomic guard then permitted exactly one accepted NavigateToPose UUID.

**P1-B result: NOT PASSED (`aborted_for_safety`).** Nav2 returned `SUCCEEDED` after 3.361 seconds. The filtered-odometry path was 0.735565 m; final position error was 0.258405 m and yaw error was 0.067187 rad. Maximum command was 0.250000 m/s linear and 0.147368 rad/s angular. The final platform-controller finite-difference acceleration maxima were 0.500000 m/s² and 0.500000 rad/s². Three replans, zero recoveries, zero TF failures, zero lifecycle failures before the safety pause, zero unexpected-motion events, and zero net SLAM known-cell growth were recorded.

Approximately 1.023 seconds after Nav2 terminal success, the watchdog latched `COMMAND_STOP_TIMEOUT`. `/j100_0000/cmd_vel_nav` retained a zero but produced no new post-terminal zero within the one-second deadline; `/cmd_vel`, `/platform/cmd_vel_unstamped`, and platform-controller output all produced fresh zeros. The watchdog confirmed both cancel responses and lifecycle pause but did not emit `ABORT_STOP_CONFIRMED` or exit automatically. A separate three-second observation found all 97 command messages zero, filtered displacement `9.47e-7 m`, and no continued motion; the watchdog was then stopped manually and returned its designed abort code 42.

The 654,372-message ROS bag, manifest, config hashes, command chronology, validation report, versioned analysis, and derived metrics are stored under the run-scoped `rosbags/`, `experiments/`, and `results/` paths. Exact full launch commands, copied pre-run configuration snapshots, selection TF timestamp, individual costmap timestamps, and executed-trajectory minimum clearance remain explicitly unavailable. Nav2, SLAM, and RViz exited normally, all task processes stopped, and the final domain-105 graph was empty. The Gazebo server/controllers stopped, but its GUI emitted a teardown segmentation fault, so clean shutdown is recorded as FAIL. The actual command architecture matched the Mermaid baseline; no visualization document changed. No second goal, manual velocity, teleop input, physical-robot interaction, GPU/CUDA action, package operation, or storage-device operation occurred.

### Post-r01 Stage-Aware Watchdog Revision — Static Only

The r01 bag shows the final upstream `/j100_0000/cmd_vel_nav` zero 0.039 seconds before terminal status. The controller then legitimately became quiescent. The smoothed and mux stages decelerated until zero 0.267 seconds after terminal, the final platform controller reached zero after 0.318 seconds, raw odometry settled after 0.402 seconds, and filtered odometry settled after 0.480 seconds. The original watchdog treated terminal status as a synchronous hard-zero boundary across those asynchronous stages. Commit `ff3e317` corrected the upstream retained-zero case but still marked every post-terminal downstream nonzero as a violation, so it was only a partial fix.

The repository watchdog now permits retained-zero quiescence only for `/j100_0000/cmd_vel_nav`, only after an ordinary action terminal, only when that zero was observed during the goal and within the existing 1.0-second interval before terminal, only while its publisher remains present, and only if no later upstream nonzero is observed. Each active downstream stage may carry bounded, within-limit deceleration until its first explicit zero, which must arrive within the unchanged 1.0-second deadline; any later nonzero is a sticky reactivation failure, and stale latest-zero evidence fails safe. The alternate `/j100_0000/platform/cmd_vel` path is inactive only with no publisher and no retained nonzero evidence. Abort stop phases cannot use the upstream snapshot and require every active stage to converge to an explicit fresh zero. Raw and filtered odometry must both remain fresh, settle inside the unchanged 0.02 m/s and 0.05 rad/s envelope within 2.0 seconds, and hold it for two continuous seconds. Velocity/profile limits, reverse and rotation guards, lifecycle and clock checks, cancellation/pause behavior, publisher checks, abort exit 42, and normal confirmed-stop exit 0 remain unchanged.

The exact deterministic r01 replay now accepts the legitimate downstream decay, qualifies zeros at the recorded offsets, completes the unchanged dual-odometry hold, emits `POST_GOAL_STOP_CONFIRMED`, and returns normal exit 0. Focused failure tests retain aborts for later upstream nonzero, downstream failure to reach zero, reactivation after zero, stale command evidence, raw or filtered motion/staleness, and settle timeout. Static-only validation passed Python compilation, package-wide lint, launch/YAML parsing, all 52 focused stop-confirmation cases, clean-Humble build, and integrated package tests; `colcon test-result --verbose` reported 76 results with zero errors, failures, or skips. The watchdog still has only its `std_msgs/msg/String` event publisher and has no velocity publisher or navigation action client. No simulator, ROS runtime graph, goal, command, or robot motion was used. This does not reclassify r01 or pass P1-B.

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
- [x] Create and statically validate the separate conservative Nav2 profile, no-recovery tree, safety watchdog, and mandatory RViz configuration.
- [x] Execute P1-A visible stationary simulation preflight; runtime health and monitored stationarity passed, but the safety gate failed because competing/bypass command paths remain and map freshness was not established.
- [x] Add and statically validate repository-owned first-motion command-source isolation and controller-side conservative limits.
- [x] Rerun P1-A with QoS-correct map freshness, isolated command sources, effective controller limits, visible GUIs, and a 60-second stationary sample; all runtime gates passed except watchdog teardown.
- [x] Correct and statically validate the watchdog subscription cleanup.
- [x] Repeat P1-A after the cleanup fix; r03 stopped without motion after a watchdog lifecycle-readiness initialization timeout and child exit 42.
- [x] Diagnose and statically validate the r03 watchdog lifecycle-readiness failure with bounded lost-request retry and exact per-node status reporting.
- [x] Repeat only stationary P1-A; r04 proved watchdog `READY`, a healthy 60-second stationary interval, and normal code-0 shutdown.
- [x] Execute and record P1-B r01 with exactly one controlled 1.0 m simulation goal; classified `aborted_for_safety`, so the P1-B gate remains unpassed.
- [x] Diagnose, correct, and statically validate the complete stage-aware r01 watchdog post-terminal stop-confirmation mismatch without motion.
- [ ] Runtime-revalidate the corrected stop-confirmation semantics in a separately authorized P1-B rerun.
- [ ] Execute P1-C longer simulation navigation.
- [ ] Execute P1-D map save/reload and repeatability validation.
- [ ] Execute P1-E through P1-G approved real-Jackal stationary and short-motion validations.
- [ ] Complete P1-H simulation-versus-real comparison and explicitly PASS/freeze Phase 1.
- [x] Verify one short Nav2 autonomous goal in simulation; action result `SUCCEEDED`, while the enclosing P1-B safety gate remains unpassed.
- [ ] Implement and validate the Phase 1 resource monitor.
- [x] Record the reproducible simulator smoke test.
- [x] Record the reproducible no-motion Nav2 runtime compatibility experiment.
- [x] Record the reproducible controlled-motion P1-B r01 experiment, including its safety abort and raw bag.

## Known Risks and Open Items

- The inherited IDE/Codex shell still contains Project-Zero overlays, Conda, and `ros2_env`; all baseline commands must continue to use the validated isolated Humble-only environment.
- Gazebo Fortress and Harmonic remain installed together. The packaged Humble/Clearpath baseline is now explicitly Fortress, and Harmonic must not be selected for it.
- The smoke test produced non-blocking warnings for the absent `/dev/input/ps4` joystick, GUI/QML and EGL initialization, an `ign_ros2_control` rename, controller-period mismatch, transient IMU initialization, and repeated `Unknown message type [8]` messages. Required interfaces nevertheless remained available; these warnings must be retained for later regression comparison.
- The root filesystem was 80% used at the last audit despite having approximately 371 GB free.
- The intended `Research-SAFiR/` bulk-data root does not yet exist and must not be created without explicit approval.
- FAT32 limits individual files to approximately 4 GB, requiring future ROS bag splitting, camera segmentation, point-cloud chunking, and bounded generated/model artifacts.
- The secondary disk contains unrelated data that must remain untouched.
- GPU runtime status is outside the current authorized scope.
- The workspace now contains and successfully builds `resource_aware_bringup`; 15 lifecycle-readiness, six cleanup, and 52 stop-confirmation pytest cases pass, but broader package-level coverage remains absent.
- Neither the stock SLAM Toolbox launch nor the packaged Clearpath J100 SLAM demo matches this lidar3d-only namespaced configuration without runtime interface overrides; no project-owned SLAM configuration exists yet.
- The no-motion SLAM map validates connectivity only. Mapping performance, localization accuracy, loop closure, and motion behavior remain unknown.
- The installed `clearpath_nav2_demos` 1.0.0 J100 profile remains incompatible unchanged. The repository-owned package planned and controlled one short goal successfully, but P1-B remains unpassed and broader planning/controller repeatability is untested.
- The no-motion Nav2 launch stayed active for approximately 301 seconds after lifecycle activation, exceeding the requested 90-second normal maximum because tool-wrapper/session-handoff latency and diagnostic-probe retries delayed evidence collection and shutdown. Functional evidence remains valid, but the timing overrun is a recorded procedural deviation.
- `j100_nav2.launch.py` is deliberately J100-specific and accepts an explicit namespace instead of deriving a platform and namespace from `/etc/clearpath`; using it for a different model or namespace without review is unsupported.
- The compatibility launch defaults `use_sim_time` to `true` for Phase 1 simulation. A later non-simulation use would need an explicit `use_sim_time:=false` and a separate safety review.
- The normal Nav2 profile retains its 1.0 m/s linear and effective 1.0 rad/s angular FollowPath caps and must not be selected for controlled Phase 1 motion. P1-B r01 exercised the dedicated profile and stayed within its 0.25 m/s, 0.40 rad/s, and downstream 0.50 acceleration/deceleration envelope.
- P1-B exercised nominal no-recovery goal execution: Nav2 succeeded with zero recoveries. This is a single short simulation result, not repeatability or a P1-B pass.
- In r02 the watchdog failed duplicate-subscription teardown; in r03 lost `GetState` futures prevented readiness; r04 closed both stationary defects. P1-B r01 exposed a stage-ownership mismatch: upstream zero preceded terminal while downstream stages were still legitimately decelerating. The complete stage-aware contract is resolved statically with exact upstream quiescence, bounded downstream convergence-to-zero, sticky post-zero reactivation detection, fresh command evidence, and mandatory dual-odometry evidence; motion-time proof is still pending.
- A ROS-only watchdog cannot guarantee a stop after total DDS, simulator, or lifecycle-manager failure. Visible human supervision and immediate task-owned process shutdown remain mandatory fallbacks.
- The core watchdog does not implement the protocol's TF/map/scan/costmap freshness, corridor/clearance, direction-reversal-count, or progress-rate rules. Separately prevalidated passive probes and visual supervision remain mandatory; their absence blocks a motion goal.
- The first P1-A run confirmed unsafe command paths and disabled platform-controller enforcement. The repository wrapper then isolated those paths and enforced the limits in r02; P1-B r01 exercised that protected path during one short goal. Broader routes and repeatability remain untested.
- The r02 duplicate-subscription cleanup exception and r03 lifecycle-readiness timeout did not recur in r04. P1-B exercised the watchdog's `ABORT` → two confirmed cancels → confirmed lifecycle pause → `STOP_REQUESTS_CONFIRMED` path during motion, but the upstream publication mismatch prevented `ABORT_STOP_CONFIRMED` and automatic exit.
- The Phase 1 RViz profile rendered the robot, live map, TF, lidar, both costmaps, and global plan during the one-goal motion. Visual evidence remains limited to this single simulation route.
- `/j100_0000/plan` and hidden NavigateToPose feedback/status interfaces were exercised and recorded live: four plans, 336 feedback messages, and terminal status 4. The bag used the actual isolated/disabled first-motion command endpoint names after repository remapping.
- P1-B r01 clean shutdown failed conservatively: the watchdog required manual SIGINT after its designed abort code 42, and the Gazebo GUI emitted a teardown segmentation fault despite clean server/controller stop and a clear final task graph.
- Minimum obstacle clearance is not published directly and may require offline scan/TF/footprint derivation. The simulated LaserScan has a 0.9 m minimum supported range, so close-clearance derivation needs separate validation and must be reported as unavailable if it cannot be made reliable.

## Next Action

Separately authorize and repeat only P1-B with the corrected watchdog to validate formal post-terminal stop confirmation and normal watchdog shutdown at runtime.

# Experiment Protocol

## Purpose and Scope

This protocol defines how experiments for resource-aware off-road exploration are planned, executed, validated, and reported. It applies to Clearpath/Gazebo, HERCULES, and eventual Jackal or Husky trials. During Phase 1, use it only for the reproducible ROS 2, Nav2, simulation, and resource-monitoring baseline.

The protocol does not authorize an experiment, physical-robot motion, GPU access, package installation, or storage changes. Those actions remain subject to the project safety rules and explicit approvals.

## Core Principles

- Register the hypothesis, primary metric, success criteria, and exclusions before a run.
- Change one experimental factor at a time when comparing planners.
- Keep safety-related local perception and Nav2 behavior constant across planner comparisons.
- Treat raw data as immutable. Derive results with versioned scripts and configurations.
- Append experiment records and amendments; do not rewrite completed records.
- Report failed, aborted, and invalid runs as well as successful runs.
- Never infer or fabricate a missing measurement. Mark it `not_collected` and explain why.

## Baseline Ladder

| ID | Baseline | Included capability | Excluded experimental capability |
|---|---|---|---|
| B0 | Standard Nav2 | Nav2 navigation over a fixed, predeclared route or goal set | Autonomous frontier selection and resource-aware scoring |
| B1 | Frontier exploration | Frontier detection and scoring from information gain and travel distance | Learned traversability, aerial priors, and resource cost |
| B2 | Local traversability-aware exploration | B1 plus onboard local terrain/traversability cost | Aerial/global priors and resource cost |
| B3 | Aerial-prior exploration | B2 plus registered aerial/global prior information | Explicit energy and compute-aware frontier cost |
| B4 | Resource-aware exploration | B3 plus energy cost, compute cost, degraded modes, reserve constraint, and return behavior | None of the planned resource-aware components |

B0 is a navigation reference rather than an autonomous exploration method. Its route or goal sequence must be declared before the run. B1 through B4 must use the same immediate-safety layer wherever technically possible. Features not yet implemented must be marked `not_available`; do not simulate their inclusion in a baseline label.

## Experiment Registration

Before each comparison, record:

- experiment ID and run status;
- research question, alternative hypothesis, and null hypothesis;
- independent variable and exact B0–B4 baseline;
- primary metric and expected direction of change;
- secondary metrics;
- evaluation area and coverage definition;
- planned repetitions and random seeds;
- start, completion, timeout, abort, and invalidation criteria;
- controlled variables;
- intended analysis and aggregation method;
- known risks and required approvals.

A hypothesis should be falsifiable. For example: “Under the same world, start state, and mission budget, B1 increases mapped-area coverage over B0.” Define the magnitude or statistical test before collecting data whenever the experiment supports it.

## Required Metadata

Record metadata in the experiment entry and, when practical, in a machine-readable manifest:

- UTC start and end time, with local timezone recorded separately;
- Git commit, branch, and whether the worktree was dirty;
- patch or change reference for any uncommitted experiment code;
- host identifier, operating system, ROS distribution, Python version, and workspace overlay order;
- robot model or simulator and version;
- world, map, terrain, route, initial pose, goal set, and coordinate frames;
- baseline ID, planner implementation, launch file, parameters, and configuration hashes;
- sensor set, topic names, message types, QoS, and expected rates;
- mission budget, speed/acceleration limits, reserve threshold, and return policy;
- random seeds and deterministic/nondeterministic settings;
- operator, observer, and approval references where applicable;
- data collection clocks, units, sampling rates, and metric sources;
- deviations, interventions, faults, and safety events.

Record dependency or image identifiers when they materially affect reproducibility. Do not install or update dependencies as part of experiment logging.

## Controlled Variables

Keep the following fixed within a comparison unless one is the declared independent variable:

- robot/simulator model, payload, sensor configuration, and local safety stack;
- world/map revision, evaluation boundary, start pose, and goal or frontier initialization;
- terrain and obstacle layout; for real trials, record weather, surface condition, and lighting;
- initial battery state of charge or simulated energy state;
- mission timeout, distance/coverage stop condition, and return-energy reserve;
- Nav2 controller, planner, costmaps, recovery behaviors, speed limits, and tolerances;
- map resolution, coverage threshold, coordinate registration, and traversability thresholds;
- compute hardware, CPU execution policy, background workload, and network conditions;
- software commit, package versions, configuration, random seed set, and logging rates.

If a variable cannot be controlled, measure it when authorized and report it as a covariate. Document every deviation before interpreting results.

## Metric Definitions

Use SI units and a shared experiment time interval. Store time series in addition to summaries when available.

| Metric | Required definition and reporting |
|---|---|
| Coverage | `evaluated explored area / eligible evaluation area * 100`, in percent. Declare eligible bounds, cell resolution, and the rule that classifies a cell as explored. Also report explored area in m². |
| Mission time | Seconds from the declared start event to completion, timeout, abort, or invalidation. State which event ended the run. |
| Path length | Integral of planar position increments in metres over the declared pose source. Record whether the source is odometry, localization, or ground truth and any filtering threshold. |
| Energy | Joules from the time integral of power. Prefer synchronized voltage and current (`power = voltage * current`); otherwise identify the calibrated source. Report total energy and, where useful, J/m and m²/J. |
| CPU | State whether the scope is host, process tree, container, or selected nodes. Report time-weighted mean, p95, and maximum utilization, plus CPU-seconds when available. |
| GPU | Collect only after explicit user approval for GPU interaction. If approval is absent, report `not_collected: GPU approval absent`, not zero. When approved, record scope/source and mean, p95, and maximum utilization. |
| RAM | Report scope/source and mean, p95, and maximum resident or used memory in MiB/GiB. |
| Temperature | Identify each sensor and location and report mean and maximum in degrees Celsius. GPU temperature is a GPU interaction and requires explicit approval; without it, omit that sensor and record why. |
| Success | Boolean result evaluated against predeclared criteria, accompanied by the terminal state and reason. |
| Interventions | Count and timestamp operator, safety, planner, recovery, reset, and data-collection interventions by category. |
| Return outcome | Record whether return was requested, trigger reason, reserve estimate at trigger, whether the defined home region was reached, time/energy to return, and reserve at completion. Use `not_applicable` when no return behavior was in scope. |

Optional derived metrics include coverage rate (m²/s), area per joule (m²/J), energy per metre (J/m), area per CPU-second, planner latency, replanning count, goal failures, and localization error. A derived result must name its input artifacts and analysis script revision.

## Trial Design and Repetitions

- Use the same declared seed set and initial conditions across B0–B4 when supported.
- Randomize or counterbalance run order when drift, battery state, weather, or warm-up effects may bias results.
- Use at least the preregistered number of repetitions; do not stop early solely because a desired trend appears.
- Aggregate repeated runs with sample count, central tendency, dispersion, and individual-run results.
- Define outlier and exclusion rules before analysis. Preserve excluded runs and state the reason.
- Separate tuning, validation, and final test environments to avoid reporting tuning performance as held-out performance.

## Artifact Layout

Use the same experiment ID across all top-level artifact directories:

```text
experiments/<experiment_id>/
  manifest.yaml
  experiment.md
  configuration/
  command_log.txt
  validation.md

rosbags/<experiment_id>/
  <recorded bag files and bag metadata>

results/<experiment_id>/
  metrics.csv
  summary.md
  events.csv
  plots/
  analysis_manifest.yaml
```

`experiments/` holds intent, metadata, configuration snapshots, approvals, and operational notes. `rosbags/` holds raw recorded messages. `results/` holds reproducible derived artifacts. Follow `DATA_MANAGEMENT.md` for the verified two-tier storage policy. Do not create the intended secondary-storage project root, write to it, move data, or create symlinks without explicit approval; every future FAT32 file must remain safely below its approximately 4 GB single-file limit.

Do not overwrite raw bags or raw telemetry. If processing changes, create a new result revision and record the source artifact checksums. Avoid committing large binary artifacts to Git unless a later repository policy explicitly requires it.

## Naming Convention

Use:

```text
YYYYMMDDTHHMMSSZ_<platform>_<environment>_<baseline>_rNN
```

Example:

```text
20260826T143000Z_jackal_clearpath-gz_b1_r01
```

Use UTC, lowercase ASCII, hyphens within a field, underscores between fields, and a two-digit or larger repetition number. Never reuse an experiment ID. Derived files should begin with the same ID or live under its uniquely named directory.

## Pre-Run Validation

Before execution, confirm and record:

- the experiment entry, hypothesis, baseline, controls, and stop criteria are complete;
- the code/configuration identity and artifact destinations are unambiguous;
- the intended platform is simulation or physical hardware;
- required topics, frames, timestamps, and metric sources are defined;
- clocks and frame transforms are consistent enough for the planned analysis;
- expected disk usage fits approved existing storage without modifying devices or mounts;
- simulator state, start pose, world revision, and seed match the manifest;
- required human and hardware approvals are present;
- GPU-dependent collection or execution is disabled unless explicitly approved.

This section describes what an authorized operator should validate; it does not authorize robot motion or GPU inspection.

## Phase 1 — First Controlled Nav2 Motion Protocol

### Status, Objective, and Boundaries

Protocol status: `static_profile_validated_execution_not_authorized`

Static review date: 2026-08-28

Experiment name: **J100 short-distance autonomous navigation sanity test**

This is a single-goal, simulation-only B0 sanity test. Its sole purpose is to verify that the already validated Nav2 stack can receive one short `NavigateToPose` goal, produce a path, command the simulated J100, avoid nearby static obstacles through the active costmaps, maintain SLAM and localization, reach the goal safely, stop, and shut down cleanly.

This is not a performance, outdoor, traversability, energy, planner-comparison, exploration, HERCULES, ML, GPU, or physical-robot experiment. An easy route through an obstacle-populated world can establish basic costmap-constrained navigation, but it cannot establish general obstacle-avoidance performance.

This protocol does not authorize runtime. Do not launch Gazebo, SLAM, or Nav2, send a navigation goal, or publish velocity merely because this protocol exists. A future simulated-motion task requires separate explicit approval.

### Fixed Environment

| Item | Required value |
|---|---|
| Robot | Simulated Clearpath J100, serial `j100-0000` |
| Namespace | `j100_0000` |
| World | Clearpath `warehouse` |
| Simulator | Gazebo Fortress 6.18.0 |
| ROS | ROS 2 Humble |
| Clearpath | 1.3.3 |
| SLAM | SLAM Toolbox 2.6.10 using the previously verified pipeline |
| Navigation | Nav2 1.1.20 through repository-owned `resource_aware_bringup` |
| Frames | `map → odom → base_link` |
| Environment | Clean `/opt/ros/humble` environment plus `ros2_ws/install` |
| Isolation | A task-specific ROS domain with `ROS_LOCALHOST_ONLY=1`; no physical-robot endpoint may be present |
| Goal count | Exactly one `NavigateToPose` goal |
| Timeout | 60.0 seconds from goal acceptance, measured by an independent monotonic wall clock |
| First-run storage | Repository NVMe experiment, bag, and result directories only |

Do not tune configuration during the run. Any configuration selected for the run must be reviewed, frozen, hashed, and recorded beforehand.

### Existing Motion Limits and Safety Gate

Static inspection of `ros2_ws/src/resource_aware_bringup/config/j100_nav2.yaml` and the generated Clearpath controller configuration found:

| Layer | Current linear limits | Current angular limits | Current acceleration/deceleration limits |
|---|---|---|---|
| DWB `FollowPath` | `min_vel_x: 0.0`, `max_vel_x: 1.0 m/s`, `max_speed_xy: 1.0 m/s` | `max_vel_theta: 4.0 rad/s` | x and yaw acceleration `10.0`; x and yaw deceleration `-10.0` |
| Nav2 velocity smoother | x range `[-1.0, 1.0] m/s` | yaw range `[-1.0, 1.0] rad/s` | x and yaw acceleration `10.0`; x and yaw deceleration `-10.0`; 20 Hz open-loop smoothing |
| Clearpath platform controller | x range `[-2.0, 2.0] m/s` | yaw range `[-4.0, 4.0] rad/s` | forward x acceleration `2.0 m/s²`, x deceleration magnitude `4.0 m/s²`, yaw acceleration/deceleration magnitude `4.0 rad/s²` |
| Nav2 behavior server | default backup speed `0.05 m/s` | rotational range `0.2–1.0 rad/s` | rotational acceleration limit `0.5 rad/s²` |

For the normal `FollowPath` command chain, the statically inferred end-to-end velocity ceilings are therefore 1.0 m/s linear and 1.0 rad/s angular; the final platform layer bounds acceleration to approximately 2.0 m/s² linear and 4.0 rad/s² angular. These are configuration-derived upper bounds, not measured motion results. The default behavior tree can also request backup or spin recovery motion, and behavior commands do not pass through the Nav2 velocity smoother.

The normal limits exceed the reviewed first-test ranges of 0.15–0.30 m/s linear and 0.3–0.5 rad/s angular. The normal `config/j100_nav2.yaml` and normal `launch/j100_nav2.launch.py` therefore remain unchanged and are not authorized for the first motion run. The separate simulation-only profile is `config/j100_nav2_first_motion.yaml`, selected only by `launch/j100_nav2_first_motion.launch.py`.

The exact parameter differences from the normal profile are:

| Parameter | Normal profile | First-motion profile |
|---|---:|---:|
| `bt_navigator.ros__parameters.default_nav_to_pose_bt_xml` | Nav2 default recovery tree | Repository `j100_first_motion_no_recovery.xml`, injected by the dedicated launch |
| `bt_navigator.ros__parameters.default_nav_through_poses_bt_xml` | Nav2 default recovery tree | Repository `j100_first_motion_through_poses_no_recovery.xml`, injected by the dedicated launch |
| `controller_server.ros__parameters.FollowPath.max_vel_x` | `1.0` | `0.25` m/s |
| `controller_server.ros__parameters.FollowPath.max_vel_theta` | `4.0` | `0.40` rad/s |
| `controller_server.ros__parameters.FollowPath.max_speed_xy` | `1.0` | `0.25` m/s |
| `controller_server.ros__parameters.FollowPath.acc_lim_x` | `10.0` | `0.50` m/s² |
| `controller_server.ros__parameters.FollowPath.acc_lim_theta` | `10.0` | `0.50` rad/s² |
| `controller_server.ros__parameters.FollowPath.decel_lim_x` | `-10.0` | `-0.50` m/s² |
| `controller_server.ros__parameters.FollowPath.decel_lim_theta` | `-10.0` | `-0.50` rad/s² |
| `controller_server.ros__parameters.FollowPath.trans_stopped_velocity` | `0.25` | `0.05` m/s |
| `behavior_server.ros__parameters.behavior_plugins` | spin, backup, drive-on-heading, assisted-teleop, wait | wait only |
| `behavior_server.ros__parameters.max_rotational_vel` | `1.0` | `0.40` rad/s, defense in depth while spin remains disabled |
| `velocity_smoother.ros__parameters.max_velocity` | `[1.0, 0.0, 1.0]` | `[0.25, 0.0, 0.40]` |
| `velocity_smoother.ros__parameters.min_velocity` | `[-1.0, 0.0, -1.0]` | `[0.0, 0.0, -0.40]` |
| `velocity_smoother.ros__parameters.max_accel` | `[10.0, 0.0, 10.0]` | `[0.50, 0.0, 0.50]` |
| `velocity_smoother.ros__parameters.max_decel` | `[-10.0, 0.0, -10.0]` | `[-0.50, 0.0, -0.50]` |

`min_vel_x` was already `0.0` and remains unchanged. Setting the smoother's minimum x velocity to `0.0` prevents FollowPath reverse output in this profile. Lowering `trans_stopped_velocity` to `0.05` keeps DWB's rotate-to-goal transition below the new `0.25` m/s full-speed cap instead of treating full test speed as stopped.

The velocity smoother runs at 20 Hz in open-loop mode. With 0.50 m/s² linear and 0.50 rad/s² angular limits, x may change by at most approximately 0.025 m/s and yaw by 0.025 rad/s per smoothing tick on the normal FollowPath command chain. During the first P1-A run, the generated platform controller remained looser and competing mux sources remained outside Nav2's smoother. That historical result remains a failed gate.

For the P1-A rerun and every later first-motion run, `j100_first_motion_simulation.launch.py` is the required simulator entry point. It keeps `/etc/clearpath` read-only with `generate:=false`, rejects non-`/opt/ros/humble` Clearpath overlays, loads repository-owned `j100_first_motion_control.yaml`, quarantines both directions of the Gazebo command bridge, disconnects marker/joy/RC mux inputs, and leaves only the smoothed Nav2 `cmd_vel` input connected to the stock mux. `j100_nav2_first_motion.launch.py` separately routes the wait-only behavior server's command output to an isolated topic.

The repository controller profile enables the installed Humble `diff_drive_controller` velocity and acceleration enforcement flags. It limits x to `[0.0, 0.25]` m/s, yaw to `[-0.40, 0.40]` rad/s, linear acceleration to `[-0.50, 0.50]` m/s², and angular acceleration to `[-0.50, 0.50]` rad/s². This is defense in depth after DWB and the velocity smoother. It does not authorize motion or prove the remaps at runtime; P1-A remains failed until the revised graph passes a stationary preflight.

### First-Test Recovery Decision

Motion-capable behavior-server plugins are disabled only in the first-motion profile: the server loads `wait` but does not load spin, backup, drive-on-heading, or assisted-teleop. The dedicated launch injects repository-owned no-recovery trees for both action servers exposed by Humble. The permitted NavigateToPose tree contains only periodic `ComputePathToPose` and `FollowPath`. The fallback NavigateThroughPoses tree likewise has no recovery branch, but that action remains prohibited and causes an immediate watchdog abort if observed. A planning or controller failure therefore terminates the action instead of initiating recovery motion.

This double gate is required because Humble's behavior server publishes directly to its `cmd_vel` output and bypasses the Nav2 velocity smoother. Although `rotational_acc_lim` is already `0.5`, Spin uses it for braking-speed selection rather than as a previous-command slew limiter; a parameter-only Spin configuration cannot guarantee the requested 0.50 rad/s² acceleration envelope. Disabled plugin parameter blocks remain in the full profile as dormant copied configuration, but they are not listed in `behavior_plugins` and are not loaded. Any recovery count or motion-capable recovery action observed during the future test is an abort and configuration-integrity failure.

### Static Validation Record

Revalidated on 2026-08-30 in a clean ROS 2 Humble shell: the first-motion YAML, no-recovery behavior trees, launch descriptions, watchdog syntax and configuration, RViz display contract, repository controller limits, manifest dependencies, and package build passed static checks. No ROS node, simulator, navigation action, or velocity publisher was started.

On 2026-08-28, the first-motion assets passed YAML/RViz/XML parsing, Python compilation and AST checks, exact 16-leaf semantic comparison against the normal profile, launch-time behavior-tree path rewriting, launch-description imports, `ros2 launch --show-args`, installed-executable discovery, `ament_flake8`, and `rosdep check --from-paths src --ignore-src`. A clean ROS 2 Humble `colcon build --symlink-install` completed with one package built. The AST safety check found exactly one watchdog publisher of type `std_msgs/msg/String`, no velocity publisher, no navigation action client, and only lifecycle-state, CancelGoal, and lifecycle-manager service clients.

The normal repository Nav2 YAML and launch file have no Git diff. Before and after validation, the inspected reference hashes under `/opt/ros/humble` and `/etc/clearpath` matched. The source contains no Project-Zero path. The later simulator wrapper intentionally reads the installed `/opt/ros/humble` packages and existing `/etc/clearpath` configuration, but uses `generate:=false` and performs no installed-system write or modification. These are static/build results only: no motion test was executed and no navigation goal or velocity command was sent.

### Live Goal-Selection Procedure

Do not hard-code goal coordinates before the live map exists.

1. Confirm the simulated robot has remained stationary for at least five continuous seconds: no nonzero command, at most 0.01 m odometric displacement, and at most 0.0175 rad (1 degree) yaw change.
2. Confirm that `/map`, both costmaps, the lidar3d scan, and `map → odom → base_link` are live and current.
3. Transform the current `base_link` pose into `map` and record the start x, y, yaw, map timestamp, and TF timestamp.
4. Form candidate goal centers 1.0–2.0 m forward from that live pose, initially on the robot's heading and, only if necessary, with a small lateral offset that does not create a steep turn.
5. Inspect each complete robot-footprint corridor from start to candidate on the live map and both costmaps. Reject a candidate if any part is unknown, occupied, lethal, or inscribed; if the planned robot centerline comes within 0.8 m of a mapped obstacle, matching the configured inflation radius; or if that clearance cannot be established conservatively.
6. Reject any candidate involving a narrow doorway, dynamic obstacle, non-flat floor, reverse maneuver, sharp turn, unknown destination, or travel outside the observed local-costmap area.
7. Choose the shortest qualifying candidate and set its orientation to the initial/path heading. Require no more than 0.1745 rad (10 degrees) of planned final rotation.
8. Before action submission, record the exact selected start and goal poses, straight-line distance, map/costmap timestamps, corridor evidence, estimated clearance, and configuration hashes in the run manifest.
9. If no candidate qualifies, send no goal and classify the setup attempt as `infrastructure_failure`.

Live selection occurs before the timed motion interval and is then frozen. The timed interval begins only when the action server accepts the one recorded goal, preserving B0 preregistration without inventing coordinates before a live map is available.

### Mandatory Visual Supervision for Simulation Motion

Every runtime simulation test involving robot movement must run with both the Gazebo GUI and RViz2 open, visible, and continuously available to the user. A motion-enabled simulation must never run headlessly. This is a pre-goal safety gate, not an optional diagnostic convenience.

For this test, use `launch/j100_phase1_rviz.launch.py` with `rviz/j100_nav2_phase1.rviz`. Before a goal is sent, the user must visually confirm:

- the J100 is visible and stationary in the Gazebo GUI;
- RViz uses fixed frame `map`;
- RobotModel is available from `/j100_0000/robot_description`;
- the `map → odom → base_link` TF chain is coherent through the namespaced TF remaps;
- `/j100_0000/sensors/lidar3d_0/scan` is visible;
- `/map` is visible and current;
- `/j100_0000/local_costmap/costmap` is visible;
- `/j100_0000/global_costmap/costmap` is visible; and
- the `/j100_0000/plan` Path display is enabled and correctly subscribed, with the produced path visually checked immediately after goal acceptance.

The repository RViz profile intentionally omits GoalTool, SetInitialPose, PublishPoint, and the Navigation 2 panel so opening the required visualization cannot itself submit a goal. If the Gazebo GUI is absent, the robot is not visibly stationary, RViz fails to open, any mandatory RViz display is wrong or unavailable, or visual monitoring cannot continue, stop before sending a navigation goal and classify the setup attempt as `infrastructure_failure`.

### Required Logging

Use one unique experiment ID and the repository's NVMe layout under `experiments/`, `rosbags/`, and `results/`. Record the Git/worktree state, configuration hashes, clean-shell environment, ROS domain, launch commands, task-owned process IDs, selected poses, goal UUID, wall-clock and simulation timestamps, interventions, warnings, and terminal state.

The following required bag topics were observed in the prior stationary runtime or are the exact command-chain names resolved from the installed launch:

```text
/clock
/j100_0000/platform/odom
/j100_0000/platform/odom/filtered
/j100_0000/sensors/lidar3d_0/scan
/j100_0000/tf
/j100_0000/tf_static
/map
/map_metadata
/j100_0000/local_costmap/costmap
/j100_0000/global_costmap/costmap
/j100_0000/cmd_vel_nav
/j100_0000/cmd_vel
/j100_0000/platform/cmd_vel_unstamped
/j100_0000/platform_velocity_controller/cmd_vel_out
/j100_0000/platform/cmd_vel
/j100_0000/first_motion_watchdog/event
```

`/j100_0000/cmd_vel_nav` is the controller output before smoothing; `/j100_0000/cmd_vel` is the smoothed Nav2 output. The downstream platform topics preserve command attribution through the mux/controller chain, and the watchdog event topic records readiness, terminal-stop confirmation, and any latched abort. Also record the three configured competing mux inputs so unexpected command sources can be ruled out:

```text
/j100_0000/joy_teleop/cmd_vel
/j100_0000/rc_teleop/cmd_vel
/j100_0000/twist_marker_server/cmd_vel
```

The installed interfaces statically resolve these additional required topics:

```text
/j100_0000/plan
/j100_0000/navigate_to_pose/_action/status
/j100_0000/navigate_to_pose/_action/feedback
/j100_0000/navigate_through_poses/_action/status
```

`/j100_0000/plan` is `nav_msgs/msg/Path`. The hidden NavigateToPose status and feedback topics provide terminal state, distance remaining, and recovery count. The NavigateThroughPoses status topic is recorded only to prove that the prohibited action remained inactive. Because the first-motion behavior server intentionally does not load Spin or BackUp, their action status endpoints must be absent; unexpected presence is a configuration-integrity failure, not a missing-log failure. These hidden interfaces were not exercised by the stationary run, so the future preflight must confirm their exact live names and types before starting the recorder; do not satisfy the logging gate with an unverified guess. Record hidden topics explicitly. Capture the action client's goal pose, UUID, acceptance, result, and terminal-status transcript separately because a topic-only bag does not capture the action service exchange completely.

Record these lifecycle transition topics and retain the monitor's periodic state checks:

```text
/j100_0000/controller_server/transition_event
/j100_0000/smoother_server/transition_event
/j100_0000/planner_server/transition_event
/j100_0000/behavior_server/transition_event
/j100_0000/bt_navigator/transition_event
/j100_0000/waypoint_follower/transition_event
/j100_0000/velocity_smoother/transition_event
/j100_0000/local_costmap/local_costmap/transition_event
/j100_0000/global_costmap/global_costmap/transition_event
```

These names resolve from the lifecycle-node names observed in the stationary run and the standard lifecycle interface. Confirm their live names and `lifecycle_msgs/msg/TransitionEvent` types before the goal; a mismatch blocks execution rather than permitting a guessed substitute.

Start the bag before live goal selection. Before sending the goal, prove that it has received `/clock`, both odometry sources, scan, TF, map, both costmaps, command topics, path publisher presence, and action status. Continue through the terminal state and settled stop. Do not record PointCloud2 or camera topics for this test.

The short bag must remain on the NVMe and is expected to remain safely below 4 GB. Future long recordings intended for the existing FAT32 bulk-data tier must use prevalidated bag splitting so every file remains safely below the FAT32 single-file limit. This protocol does not implement splitting, configure an HDD path, or modify storage.

### Runtime Monitors and Immediate-Stop Criteria

An independent monotonic-wall-clock watchdog must be running before goal submission. Monitors may observe and cancel or stop task-owned processes, but must not publish velocity.

| Category | Immediate-stop condition |
|---|---|
| TF | `map → odom` or `odom → base_link` is unavailable at the current simulation time continuously for more than 2.0 wall-clock seconds, or repeated extrapolation prevents planning/control for more than 2.0 seconds |
| Localization / SLAM | `/slam_toolbox` exits; `/map` has no new message for 12 seconds while `/clock` and scans advance; or repeated transform extrapolation prevents navigation |
| Navigation | `planner_server` or `controller_server` exits, or any required managed node unexpectedly leaves `active` |
| Pre-goal motion | Before action acceptance, any command magnitude exceeds 0.001 m/s or 0.001 rad/s, odometric displacement exceeds 0.01 m, or yaw changes more than 0.0175 rad |
| Reverse or recovery motion | A backup or substantial-spin recovery begins; commanded x is below -0.02 m/s for 0.25 seconds; or measured body-forward velocity is below -0.05 m/s for 0.50 seconds |
| Rotation / oscillation | Angular motion exceeds the approved limit; unrequested accumulated rotation exceeds 0.7854 rad (45 degrees); command direction reverses materially four times within five seconds; or the robot makes less than 0.10 m progress over ten seconds while motion is commanded |
| Clearance / corridor | Collision/contact occurs; the footprint intersects unknown, inscribed, lethal, or occupied space; the robot center enters the rejected inflation region; or lateral deviation from the recorded straight corridor exceeds 0.50 m |
| Velocity | Any command or measured magnitude exceeds the approved test maximum of 0.25 m/s linear or 0.40 rad/s angular, allowing only the watchdog's 0.000001 numeric comparison epsilon |
| Costmap / lidar | No lidar3d scan for 1.0 second while `/clock` advances; no local costmap for 1.5 seconds; no global costmap for 3.0 seconds; a frame/dimension becomes invalid; or obstacle representation clearly becomes unusable |
| Clock / logging | `/clock` stalls for more than 2.0 wall-clock seconds during motion, or any required evidence stream becomes unavailable such that the run can no longer be interpreted |
| Goal timeout | No terminal action state within 60.0 monotonic wall-clock seconds after goal acceptance |

The repository-owned implementation is `scripts/j100_first_motion_watchdog.py`, configured by `config/j100_first_motion_watchdog.yaml` and started separately with `launch/j100_first_motion_watchdog.launch.py`. It is not part of the normal Nav2 launch and is not automatically started by the first-motion Nav2 launch; the future operator starts it only after all visual gates pass.

Before beginning its five-second stationarity window, the watchdog requires a fresh advancing `/clock`, fresh raw and filtered odometry, all nine validated Nav2 lifecycle services in primary state `active`, both navigation cancel services, the lifecycle-manager pause service, and publishers for the required odometry, command-chain, and action-status endpoints. Any prerequisite loss resets the window. It reports `READY` only after those prerequisites remain present for five continuously observed stationary wall-clock seconds. It observes:

- raw and filtered odometry;
- the pre-smoother, smoothed, mux/controller-input, simulator-command, and final limited controller-output velocity stages;
- both navigation action status topics, while permitting only one NavigateToPose goal; and
- the lifecycle state services for controller, smoother, planner, behavior, BT navigator, waypoint follower, velocity smoother, and both costmap child nodes.

All timing uses Python's monotonic wall clock and a steady ROS timer, so a paused or failed simulation clock cannot suspend the 60-second timeout. It latches the first violation for non-finite or over-limit velocity, pre-goal displacement/yaw/velocity, command x below `-0.02` m/s for 0.25 seconds, measured x below `-0.05` m/s for 0.50 seconds, rotation at or above 0.30 rad/s with at most 0.02 m/s translation for 2.0 seconds, accumulated rotation over 0.7854 rad, stale odometry, stale simulation clock, lifecycle or required-endpoint failure, a prohibited/second/early goal, failure to settle after a terminal goal, or the 60-second goal timeout. The in-node timeout starts on the first observed active NavigateToPose status; the future action client must enforce the authoritative 60.0-second deadline from its own acceptance timestamp because cross-topic status delivery can be later.

The watchdog has no `Twist` or `TwistStamped` publisher and no navigation action client. On its first abort it publishes a transient-local JSON event on `/j100_0000/first_motion_watchdog/event`, sends the standard all-zero cancel-all request to both navigation action families, and requests `PAUSE` from `/j100_0000/lifecycle_manager_navigation/manage_nodes`. It records service responses and treats an explicit cancel rejection, unknown-goal response, service failure, or one-second response timeout as `STOP_REQUEST_UNCONFIRMED`. It continues monitoring after an abort.

Stop confirmation distinguishes the non-actuating upstream intent source from actuator-facing downstream stages. After an ordinary action terminal, `/j100_0000/cmd_vel_nav` may become quiescent without a new message only when the terminal-epoch snapshot contains a finite zero within the 0.001 command threshold, that sample was observed during the active goal and no more than 1.0 second before the terminal epoch, its publisher remains present, its current value remains zero, and no later upstream nonzero command is observed. A later zero cannot substitute for a missing or invalid terminal snapshot, and any later upstream nonzero remains latched even if followed by zero. This exception is locked to that one topic and is only provisional evidence. Because the command stages are asynchronous, bounded commands that remain inside all existing velocity, reverse, and rotation protections may continue downstream while the smoother and platform controller decelerate. Each of `/j100_0000/cmd_vel`, `/j100_0000/platform/cmd_vel_unstamped`, and `/j100_0000/platform_velocity_controller/cmd_vel_out` must reach its first explicit zero within the unchanged 1.0-second command-stop deadline and retain fresh zero evidence; any nonzero after that stage's qualifying zero is a sticky fail-safe reactivation. The alternate `/j100_0000/platform/cmd_vel` path qualifies as inactive only when it has no publisher and no retained nonzero evidence; if active, it follows the same downstream rule. During an abort stop phase, the upstream quiescence exception is disabled: every active/required stage may converge under the existing safety limits but must publish an explicit fresh zero within the same deadline. A stale zero, missed deadline, publisher loss, or post-qualification reactivation prevents confirmation and fails safe.

Both raw and filtered odometry must enter the unchanged 0.02 m/s and 0.05 rad/s settled envelope within 2.0 seconds, stay fresh, and hold that envelope continuously for a further two seconds before the watchdog emits the formal `POST_GOAL_STOP_CONFIRMED` or `ABORT_STOP_CONFIRMED` event. An odometry gap longer than the configured 1.0-second freshness limit breaks the hold and triggers fail-safe stop-verification failure. During an ordinary terminal stop, the simulation clock, required lifecycle states, abort services, and required publishers must also remain healthy; a loss converts the stop into an abort. After a safety abort that occurred before stop verification, automatic exit additionally requires fresh strict stop evidence plus confirmed responses from both cancel services and the lifecycle pause request; the abort remains latched and exits code 42. A rejection, failure, response timeout, or failure of stop evidence itself remains latched and deliberately keeps the watchdog alive for human task-process shutdown, which also returns code 42. Any command or odometric motion above the stop envelope during the short exit grace period revokes stop confirmation, cancels automatic exit, and restarts stop verification. A formally confirmed ordinary stop schedules normal code-0 watchdog exit. It never sends a goal or replacement velocity.

This core watchdog intentionally does not claim the protocol's TF-chain, SLAM/map, lidar, costmap, footprint/corridor, direction-reversal-count, or progress-rate checks. Those remain mandatory through separately prevalidated passive probes plus continuous Gazebo/RViz supervision; absence of that evidence blocks step 18. A ROS-only monitor cannot guarantee a stop after total DDS, simulator, external publisher, or lifecycle-manager failure and is not a physical emergency stop. The repository wrapper and controller profile passed P1-A and were exercised by P1-B r01; the complete stage-aware post-terminal stop-convergence semantics are statically validated but still require a separately authorized runtime revalidation. Immediate human task-process shutdown remains the fallback whenever stop confirmation fails.

A rejected, aborted, or otherwise unsuccessful goal must transition immediately to stop verification and terminal logging. It is not automatically `aborted_for_safety`: after a verified safe stop, it may remain a valid failed-navigation result. It becomes a safety abort only if a separate safety threshold is triggered. An infrastructure fault that creates unsafe motion is classified as a safety abort.

### Abort Response

1. Latch and timestamp the first abort reason.
2. Request cancel-all once; this protocol permits only the single `NavigateToPose` goal. Do not send a replacement goal or publish a replacement velocity.
3. Require all active controller, smoothed, mux, simulator-command, and downstream command paths to reach zero within 1.0 second. Require raw and filtered odometry to settle below 0.02 m/s and 0.05 rad/s within 2.0 seconds and remain freshly observed there for two continuous seconds.
4. If command or motion does not settle, stop task-owned Nav2 immediately. If unsafe simulated motion continues, stop the task-owned simulator immediately; safety overrides the normal shutdown order.
5. When safe, retain enough post-event logging to capture the action state, command decay, final pose, and fault, then stop the recorder.
6. Shut down remaining task-owned components, verify cleanup, preserve every artifact, and assign one classification.

### Phase 1 Metrics

| Metric | Definition |
|---|---|
| Goal distance | Euclidean map-frame distance in metres from the recorded start pose to goal pose |
| Actual path length | Sum of planar filtered-odometry increments of at least 0.001 m from goal acceptance through settled stop; treat smaller increments as stationary numerical jitter and report any data gaps |
| Completion time | Monotonic wall-clock seconds from goal acceptance to terminal status; report simulation-time duration separately |
| Goal success | Boolean true only when the action terminal state is `SUCCEEDED`; record the status code and reason |
| Final position error | Euclidean map-frame distance from the settled final `base_link` pose to the goal |
| Final yaw error | Wrapped absolute map-frame yaw difference between the settled final pose and goal |
| Maximum linear/angular velocity | Maximum absolute controller, smoothed/downstream, and filtered-odometry values, reported separately |
| Replans | Number of distinct `/j100_0000/plan` publications after the initial valid path |
| Recoveries | Maximum NavigateToPose feedback `number_of_recoveries`; expected exactly zero, cross-checked against the no-recovery tree hashes and absence of Spin/BackUp action endpoints |
| Minimum obstacle clearance | If valid scan/TF/footprint data support it, minimum distance from transformed obstacle points to the J100 footprint; otherwise `not_available` with reason |
| Lifecycle failures | Count, identity, state, and duration for required nodes that leave `active` or become unreachable |
| TF failures | Count, duration, and affected TF edge for each threshold violation |
| Unexpected motion events | Count and timestamp pre-goal, reverse, rotation, oscillation, corridor, velocity, and post-goal motion events |

Energy and compute metrics are deliberately outside this first sanity test.

### PASS Criteria

The first controlled navigation result is PASS only if all 15 criteria hold:

1. Robot is stationary before goal.
2. Valid map exists.
3. Valid TF exists.
4. Nav2 lifecycle nodes are active.
5. Lidar reaches both costmaps.
6. Goal is inside known free space.
7. Planner produces a valid path.
8. Robot begins controlled motion only after goal.
9. Robot follows the path without collision.
10. Goal succeeds.
11. Robot stops at goal.
12. No persistent TF error occurs.
13. No Nav2 node crashes.
14. No emergency abort condition occurs.
15. Clean shutdown succeeds.

For criterion 3, valid TF means the complete current `map → odom → base_link` chain. For criterion 7, a valid path is finite, nonempty, map-framed, and confined to traversable space. For criterion 10, success is the `NavigateToPose` `SUCCEEDED` terminal state. For criterion 11, commands must reach zero within 1.0 second and filtered motion must remain below 0.02 m/s and 0.05 rad/s for two continuous seconds. Criterion 15 also requires no remaining task-owned ROS process or endpoint.

Run classification and navigation PASS are separate. A correctly captured goal failure can be a valid experiment with `Goal success: false`; a `valid_with_deviations` run may be a navigation PASS only when its deviations weaken none of the 15 criteria.

### Run Classification

- `valid`: The preregistered procedure completed, required data are complete and interpretable, and no material deviation occurred. Validity does not imply navigation success.
- `valid_with_deviations`: Required data remain interpretable, but a documented deviation occurred that does not compromise safety or the primary conclusion.
- `invalid`: A protocol, synchronization, logging, or data-integrity defect prevents the primary conclusion. Preserve the artifacts and state why they cannot be used.
- `aborted_for_safety`: A predeclared safety threshold or unsafe behavior caused goal cancellation or process termination. Preserve the evidence; do not relabel it invalid merely because it was stopped.
- `infrastructure_failure`: Simulator, ROS graph, clock, SLAM/map, logger, storage, or other non-navigation infrastructure prevented a safe start or interpretable completion. Make no claim about Nav2 performance.

Assign exactly one classification. Precedence is `aborted_for_safety`, `infrastructure_failure`, `invalid`, `valid_with_deviations`, then `valid`; safety takes precedence when an infrastructure fault also creates unsafe motion.

### Future Execution Order

The future authorized run must use exactly this order:

1. Start a clean Humble shell.
2. Source the repository overlay.
3. Launch Gazebo Fortress **with its GUI**.
4. Verify the J100 is visible and stationary.
5. Launch SLAM.
6. Launch Nav2 with the conservative first-motion profile.
7. Launch RViz2 with the project RViz configuration.
8. Verify RobotModel.
9. Verify the lidar3d LaserScan.
10. Verify `/map`.
11. Verify the local costmap.
12. Verify the global costmap.
13. Verify the planned-path display is enabled and correctly subscribed.
14. Start the safety watchdog and wait for its `READY` event.
15. Start logging and verify the required streams are captured.
16. Choose a safe 1–2 m goal in known free space.
17. Show and record the selected start pose and goal.
18. Send **one** `NavigateToPose` goal.
19. Visually monitor the robot in Gazebo and RViz.
20. Monitor all abort criteria.
21. Stop at success, failure, or the 60-second timeout; record terminal and final poses.
22. Stop logging after stop verification and terminal evidence.
23. After watchdog stop confirmation and automatic exit, close RViz and shut down Nav2.
24. Shut down SLAM.
25. Shut down Gazebo.
26. Classify the run.

The isolation, Gazebo-GUI, RViz, stationarity, interface, recorder, goal-freeze, watchdog, terminal-state, settled-stop, and cleanup checks defined above are mandatory within their corresponding steps. If either GUI fails or any mandatory display is unavailable, stop before step 18. An emergency abort may stop Nav2 or the simulator earlier; record the safety-driven order as a deviation. Only after a future run is classified should its completed entry be appended to `EXPERIMENT_LOG.md`. Do not proceed to any later research phase automatically.

## Post-Run Validation

After a run:

1. Record the terminal state and whether success criteria were met.
2. Verify that required artifacts exist and are readable without changing the raw data.
3. Check recording duration, timestamps, required topic presence, sampling gaps, and obvious clock discontinuities.
4. Record file sizes and checksums for raw and configuration artifacts when practical.
5. Label missing, truncated, corrupt, or unsynchronized data explicitly.
6. Assign exactly one classification: `valid`, `valid_with_deviations`, `invalid`, `aborted_for_safety`, or `infrastructure_failure`, with a reason.
7. Generate results only from named inputs using a versioned analysis script and configuration.
8. Append the completed entry to `EXPERIMENT_LOG.md`; add future corrections as amendments.

## Safety and Approval Boundaries

### Simulation

Simulation may be controlled automatically when it cannot command a physical robot. Confirm that ROS domains, bridges, and command topics cannot reach physical hardware before sending simulated motion commands. Record simulator faults, resets, and manual interventions.

### Physical Jackal or Husky

No automated agent may publish motion commands, execute `NavigateToPose`, activate motion-capable controllers, disable an emergency stop, or change motor safety settings on a physical robot. A physical trial requires explicit human approval and execution, a named safety operator, a tested emergency stop, a bounded operating area, communication-loss behavior, abort criteria, and a return/recovery plan. Record the approval and safety checklist in the experiment artifacts.

### GPU

Until the user gives explicit approval, do not inspect or probe the GPU, run GPU diagnostics, collect GPU telemetry, run GPU workloads, enable acceleration, change GPU-related environment or container settings, or install/remove/update/configure drivers, CUDA, cuDNN, nvcc, firmware, or power settings. This includes GPU usage and GPU-temperature monitoring. CPU-only experiments may continue if otherwise authorized. Any future approval must be recorded with its exact scope; permission for one action does not imply permission for others.

## Experiment Log Policy

Use `docs/EXPERIMENT_LOG.md` as an append-only human-readable index and record. Copy its template for each run. Do not fill in the template itself or silently edit an older entry. To correct a completed entry, append an amendment that cites the original experiment ID, explains the correction, and preserves the original result.

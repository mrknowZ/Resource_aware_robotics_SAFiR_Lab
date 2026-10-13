# resource_aware_bringup — HERCULES ROS bridge and J100 Phase-1 Nav2 bringup

An `ament_cmake` package with two unrelated halves:

- **(a) HERCULES ROS bridge** (2026-09-11 era): Python nodes that connect the HERCULES simulator
  (AirSim RPC) to ROS 2 — odometry, TF, cameras, LiDAR for OctoMap, and velocity commands to the simulated
  Husky and drone — plus a launch file with RViz. **Not used by the current pipeline**, which talks to the
  simulator directly without ROS. Only the legacy `start_rviz.sh` and `run_uav_husky_simulation.sh` started it (removed 2026-10-13;
  recover with `git checkout pre-cleanup-20261013 -- <path>`).
- **(b) J100 Phase-1 Nav2**: Nav2 configuration for a Clearpath J100 in the Clearpath/Gazebo simulation,
  a simulation-only motion watchdog, a visualization-only RViz profile, and a passive map-freshness probe.
  **Frozen evidence** (decision D-012: Gazebo kept as frozen evidence; Phase 1 not marked passed).

## Contents

| Path | What it is | Half |
|---|---|---|
| `scripts/hercules_ros_bridge.py` | Bridge: Husky and drone odometry and TF, cameras, LiDAR (OctoMap input); subscribes `/cmd_vel` → simulated Husky and `/drone/cmd_vel` → simulated drone | a |
| `scripts/hercules_camera_bridge.py` | Streams Husky `front_center` and drone cameras `0` and `3` to ROS | a |
| `scripts/hercules_twist_to_car_cmd.py` | Converts `geometry_msgs/Twist` into AirSim `CarControls` for the Husky | a |
| `scripts/hercules_uav_controller.py` | Drone services and topics: takeoff, landing, hover, teleoperation, tracking above the Husky | a |
| `launch/hercules_multi_robot.launch.py` | Bridge + OctoMap server + static TF + robot_state_publisher + RViz. Arguments: `launch_rviz` (true), `drone_port` (41451), `husky_port` (41452), `husky_api_control` (**false**) | a |
| `rviz/hercules_multi_robot.rviz`, `urdf/husky1_visual.urdf.xacro` | RViz profile and Husky visual model for the bridge | a |
| `scripts/j100_first_motion_watchdog.py` | Simulation-only safety watchdog: observes motion and Nav2 health, never publishes velocity or goals; on a violation cancels Nav2 goals and pauses the lifecycle manager | b |
| `launch/j100_nav2.launch.py` | Nav2 for a namespaced J100 (`namespace` default `j100_0000`, `use_sim_time` default true) | b |
| `launch/j100_nav2_first_motion.launch.py`, `launch/j100_first_motion_simulation.launch.py`, `launch/j100_first_motion_watchdog.launch.py` | The controlled first-motion profile, fixed to namespace `j100_0000` (the Nav2 launch refuses any other namespace; the other two hard-code it) | b |
| `launch/j100_phase1_rviz.launch.py`, `rviz/j100_nav2_phase1.rviz` | Visualization-only RViz profile (no goal tool) | b |
| `config/j100_nav2.yaml`, `config/j100_nav2_first_motion.yaml`, `config/j100_first_motion_control.yaml`, `config/j100_first_motion_watchdog.yaml` | Nav2, controller and watchdog parameters | b |
| `behavior_trees/*.xml` | Nav2 behaviour trees without recovery behaviours | b |
| `src/j100_map_freshness_probe.cpp` | Passive one-shot probe of retained and live `/map` delivery | b |
| `test/test_watchdog_*.py` | Watchdog lifecycle, cleanup and stop-confirmation tests | b |

## How to build, run and test

```bash
cd /home/holetown/resource_aware_exploration/ros2_ws
source /opt/ros/humble/setup.bash
colcon build --packages-select resource_aware_bringup
source install/setup.bash
# (a) with HERCULES running — historical path; the legacy start_rviz.sh used husky_api_control:=true
ros2 launch resource_aware_bringup hercules_multi_robot.launch.py launch_rviz:=true
```

Tests: 73 passed in the audit with ROS sourced (`colcon test --packages-select resource_aware_bringup`, or
pytest on `test/` with `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`; the exact command the audit used is unverified).

## Safety

- With `husky_api_control:=true` the bridge takes API control of the simulated Husky and drives it from
  `/cmd_vel`. `scripts/hercules_teleop.py` publishes `/cmd_vel` (audit A3).
  Keep this off any ROS domain a physical robot uses.
- Never launch the J100 Nav2 files against the real Jackal (`/j100_0751`) without explicit human approval
  (`AGENTS.md`, "Physical Robot Safety"). The first-motion profile is approved only for `j100_0000`.

## Related

[`../../README.md`](../../README.md) · [`docs/guides/hercules_ros2_integration.md`](../../../docs/guides/hercules_ros2_integration.md) ·
[`docs/status/DECISIONS.md`](../../../docs/status/DECISIONS.md) · [`docs/plans/PHASES.md`](../../../docs/plans/PHASES.md) ·
[`docs/diagrams/`](../../../docs/diagrams/README.md) (02–06, 08: Nav2 and watchdog diagrams, historical)

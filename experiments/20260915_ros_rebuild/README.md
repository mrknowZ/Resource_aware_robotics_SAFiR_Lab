# HERCULES ROS rebuild — 2026-09-15

Commit: `551394005365c2924e0728545aa9bdc57d09a611`, pre-existing dirty working tree.
Environment: desktop, ROS 2 Humble; intended simulator HERCULES Husky/UAV.
Result: package build/install PASS; package tests report 76 tests, zero failures/errors/skips. Installed bridge matches source. These tests cover existing watchdog behavior, not camera correctness.

Commands (from ros2_ws):
```bash
source /opt/ros/humble/setup.bash
colcon build --packages-select resource_aware_bringup
colcon test --packages-select resource_aware_bringup
colcon test-result --test-result-base build/resource_aware_bringup --verbose
```

Stopped the stale HERCULES launch PID 62486 with SIGINT. Restart command (repository root):
```bash
source /opt/ros/humble/setup.bash
source /home/holetown/hercules_ws/HERCULES/ros2/install/setup.bash
source ros2_ws/install/setup.bash
ros2 launch resource_aware_bringup hercules_multi_robot.launch.py launch_rviz:=true husky_api_control:=false
```
Initial launch without the HERCULES overlay failed to resolve octomap_server. Sourcing the existing overlay resolved this. Launch PID 64606 starts bridge, OctoMap, TF/model nodes and RViz; see ros_launch.log. Auto-follow remains false by launch configuration.

Runtime blocker: no Unreal process or listeners at 41451/41452 observed; bridge reports ECONNREFUSED and waits for Play. No live sensor validity or airborne state verified this turn. No Unreal restart, motion commands, model inference or system dependency changes performed.

Source inspection limitations: bridge still polls/publishes UAV LiDAR; DepthPerspective requests use pixels_as_float=False and do not establish metric float depth. Existing RViz configuration retains obsolete sensor panels. Rebuild installs the pending source but does not resolve these discrepancies.

Planner, path length, mission time, coverage, energy, CPU/GPU/RAM/temperature: not measured/not applicable (build and startup check, no mission).
Next: complete sensor-contract cleanup, then resume Unreal Play and verify actual RGB-D/GPS/LiDAR messages and terrain imagery before accepting research input. DINOv3 authorization and invalid terrain input remain handoff-reported blockers.

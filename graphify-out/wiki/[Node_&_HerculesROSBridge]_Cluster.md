# [Node & HerculesROSBridge] Cluster

> 64 nodes · cohesion 0.04

## Key Concepts

- [build_detailed_report_2026-10-06.js](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L1) (26 connections)
- **Node** (13 connections)
- [HerculesROSBridge](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_ros_bridge.py#L43) (12 connections)
- [HerculesUAVController](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_uav_controller.py#L26) (10 connections)
- [HerculesCameraBridge](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_camera_bridge.py#L23) (6 connections)
- [.connect_sim()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_uav_controller.py#L90) (5 connections)
- [runs()](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L17) (4 connections)
- [.capture_and_publish()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_camera_bridge.py#L77) (4 connections)
- [.sensor_loop()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_ros_bridge.py#L434) (4 connections)
- [.control_loop()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_uav_controller.py#L158) (4 connections)
- [generate_launch_description()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/launch/terrain.launch.py#L11) (4 connections)
- [figure()](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L55) (3 connections)
- [WARN](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L13) (3 connections)
- [main()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_camera_bridge.py#L152) (3 connections)
- [.telemetry_loop()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_ros_bridge.py#L233) (3 connections)
- [main()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_ros_bridge.py#L552) (3 connections)
- [.takeoff_callback()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_uav_controller.py#L100) (3 connections)
- [main()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_uav_controller.py#L215) (3 connections)
- [hercules_ros_bridge.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_ros_bridge.py#L1) (3 connections)
- [bullet()](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L24) (2 connections)
- [caption()](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L26) (2 connections)
- [num()](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L25) (2 connections)
- [p()](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L16) (2 connections)
- [.ensure_connected()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_camera_bridge.py#L58) (2 connections)
- [generate_launch_description()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/launch/hercules_multi_robot.launch.py#L18) (2 connections)
- *... and 39 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class HerculesCameraBridge {
        +hercules_camera_bridge.py()
        +.__init__()
        +.ensure_connected()
        +.capture_and_publish()
    }
    class HerculesROSBridge {
        +hercules_ros_bridge.py()
        +.__init__()
        +.check_connection()
        +.cmd_vel_cb()
        +.drone_vel_cb()
        +.takeoff_cb()
        +.land_cb()
        +.follow_cb()
        +.telemetry_loop()
        +.sensor_loop()
    }
    class HerculesUAVController {
        +hercules_uav_controller.py()
        +.__init__()
        +.connect_sim()
        +.takeoff_callback()
        +.land_callback()
        +.set_follow_callback()
        +.cmd_vel_callback()
        +.control_loop()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/launch/hercules_multi_robot.launch.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/launch/hercules_multi_robot.launch.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/launch/j100_first_motion_watchdog.launch.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/launch/j100_first_motion_watchdog.launch.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/launch/j100_phase1_rviz.launch.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/launch/j100_phase1_rviz.launch.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_camera_bridge.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_camera_bridge.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_ros_bridge.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_ros_bridge.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_uav_controller.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_uav_controller.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/launch/terrain.launch.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/launch/terrain.launch.py)

## Audit Trail

- EXTRACTED: 148 (83%)
- INFERRED: 31 (17%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

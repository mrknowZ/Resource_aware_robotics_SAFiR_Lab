# [Parameters & main()] Cluster

> 112 nodes · cohesion 0.03

## Key Concepts

- [Parameters](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/core.py#L13) (25 connections)
- [.destroy_node()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L589) (17 connections)
- [.publish()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py#L88) (15 connections)
- [main()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py#L133) (14 connections)
- **Node** (13 connections)
- [estimate()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/core.py#L53) (12 connections)
- [HerculesROSBridge](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_ros_bridge.py#L43) (12 connections)
- [HerculesUAVController](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_uav_controller.py#L26) (10 connections)
- [TerrainMapper](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py#L23) (9 connections)
- [Teleop](file:///home/holetown/resource_aware_exploration/scripts/hercules_teleop.py#L45) (8 connections)
- [test_geometry.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_geometry.py#L1) (8 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/lane_drive_operator.py#L38) (8 connections)
- [test_final_checkpoint_roundtrip_through_build_costmap()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_final_train.py#L45) (8 connections)
- [transform()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/core.py#L46) (7 connections)
- [test_watchdog_cleanup.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_cleanup.py#L1) (7 connections)
- [core.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/core.py#L1) (7 connections)
- [test_core.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_core.py#L1) (7 connections)
- [test_ros_messages.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_ros_messages.py#L1) (7 connections)
- [.receive()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py#L51) (7 connections)
- [test_views_field_and_dino_path_with_stub()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py#L133) (7 connections)
- [HerculesCameraBridge](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_camera_bridge.py#L23) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/hercules_teleop.py#L132) (6 connections)
- [rotation()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/core.py#L35) (5 connections)
- [.connect_sim()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_uav_controller.py#L90) (5 connections)
- [node.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py#L1) (5 connections)
- *... and 87 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Parameters {
        +core.py()
        +.__post_init__()
    }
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
    class Teleop {
        +hercules_teleop.py()
        +.__init__()
        +._status_cb()
        +.set_from_key()
        +._call()
        +.tick()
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
    class TerrainMapper {
        +node.py()
        +.__init__()
        +.receive()
        +.publish()
    }
    Parameters --> TerrainMapper
    TerrainMapper --> Parameters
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
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_cleanup.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_cleanup.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/launch/terrain.launch.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/launch/terrain.launch.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/core.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/core.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/visualization.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/visualization.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_core.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_core.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_geometry.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_geometry.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_ros_messages.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_ros_messages.py)
- [/home/holetown/resource_aware_exploration/scripts/field/lane_drive_operator.py](file:///home/holetown/resource_aware_exploration/scripts/field/lane_drive_operator.py)
- [/home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py)
- [/home/holetown/resource_aware_exploration/scripts/hercules_teleop.py](file:///home/holetown/resource_aware_exploration/scripts/hercules_teleop.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_paper_final_train.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_final_train.py)

## Audit Trail

- EXTRACTED: 249 (57%)
- INFERRED: 191 (43%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

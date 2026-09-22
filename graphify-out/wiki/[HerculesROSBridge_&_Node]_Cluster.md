# [HerculesROSBridge & Node] Cluster

> 64 nodes · cohesion 0.04

## Key Concepts

- [.destroy_node()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L589) (16 connections)
- [HerculesROSBridge](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_ros_bridge.py#L43) (12 connections)
- **Node** (12 connections)
- [HerculesUAVController](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_uav_controller.py#L26) (10 connections)
- [main()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py#L133) (10 connections)
- [test_watchdog_cleanup.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_cleanup.py#L1) (7 connections)
- [HerculesCameraBridge](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_camera_bridge.py#L23) (6 connections)
- [HerculesTwistToCarCmd](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_twist_to_car_cmd.py#L14) (6 connections)
- [hercules_readonly.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/hercules_readonly.py#L1) (6 connections)
- [ReadOnlyLidar](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/hercules_readonly.py#L22) (5 connections)
- [.connect_sim()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_uav_controller.py#L90) (4 connections)
- [.capture_and_publish()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_camera_bridge.py#L77) (3 connections)
- [main()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_camera_bridge.py#L152) (3 connections)
- [main()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/hercules_readonly.py#L70) (3 connections)
- [.sensor_loop()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_ros_bridge.py#L434) (3 connections)
- [main()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_ros_bridge.py#L552) (3 connections)
- [main()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_twist_to_car_cmd.py#L110) (3 connections)
- [.control_loop()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_uav_controller.py#L158) (3 connections)
- [.takeoff_callback()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_uav_controller.py#L100) (3 connections)
- [main()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_uav_controller.py#L215) (3 connections)
- [hercules_ros_bridge.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_ros_bridge.py#L1) (3 connections)
- [generate_launch_description()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/launch/terrain.launch.py#L11) (3 connections)
- [watchdog_node()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_cleanup.py#L34) (3 connections)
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
    class ReadOnlyLidar {
        +hercules_readonly.py()
        +.__init__()
        +.poll()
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
    class HerculesTwistToCarCmd {
        +hercules_twist_to_car_cmd.py()
        +.__init__()
        +.cmd_vel_callback()
        +.timer_callback()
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

- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/launch/hercules_multi_robot.launch.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/launch/hercules_multi_robot.launch.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/launch/j100_first_motion_watchdog.launch.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/launch/j100_first_motion_watchdog.launch.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/launch/j100_phase1_rviz.launch.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/launch/j100_phase1_rviz.launch.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_camera_bridge.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_camera_bridge.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_ros_bridge.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_ros_bridge.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_twist_to_car_cmd.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_twist_to_car_cmd.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_uav_controller.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_uav_controller.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_cleanup.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_cleanup.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/launch/terrain.launch.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/launch/terrain.launch.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/hercules_readonly.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/hercules_readonly.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py)
- [/home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py)

## Audit Trail

- EXTRACTED: 140 (71%)
- INFERRED: 57 (29%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

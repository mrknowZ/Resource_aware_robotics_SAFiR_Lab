# [FirstMotionWatchdog & StopPhaseHarness] Cluster

> 148 nodes · cohesion 0.02

## Key Concepts

- [test_watchdog_stop_confirmation.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L1) (36 connections)
- [FirstMotionWatchdog](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L666) (28 connections)
- [._monitor_stop_phase()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L1517) (19 connections)
- [StopPhaseHarness](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L512) (18 connections)
- [command_evidence()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L47) (17 connections)
- [.destroy_node()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L589) (17 connections)
- [main()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py#L133) (14 connections)
- [.publish()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py#L88) (14 connections)
- **Node** (13 connections)
- [HerculesROSBridge](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_ros_bridge.py#L43) (12 connections)
- [._abort()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L1886) (12 connections)
- [HerculesUAVController](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_uav_controller.py#L26) (10 connections)
- [._publish_event()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L1982) (10 connections)
- [._tick()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L1732) (9 connections)
- [observe_stop_command()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L140) (9 connections)
- [Teleop](file:///home/holetown/resource_aware_exploration/scripts/hercules_teleop.py#L45) (8 connections)
- [test_watchdog_cleanup.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_cleanup.py#L1) (7 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/lane_drive_operator.py#L38) (7 connections)
- [odometry_evidence()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L112) (7 connections)
- [HerculesCameraBridge](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_camera_bridge.py#L23) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/hercules_teleop.py#L132) (6 connections)
- [HerculesTwistToCarCmd](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_twist_to_car_cmd.py#L14) (6 connections)
- [._check_velocity()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L1170) (6 connections)
- [._begin_stop_phase()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L1422) (5 connections)
- [._odom_callback()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L1086) (5 connections)
- *... and 123 more nodes in this community*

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
    class Teleop {
        +hercules_teleop.py()
        +.__init__()
        +._status_cb()
        +.set_from_key()
        +._call()
        +.tick()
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
    class FirstMotionWatchdog {
        +j100_first_motion_watchdog.py()
        +.__init__()
        +.destroy_node()
        +._parameter()
        +._validate_configuration()
        +._clock_callback()
        +._odom_callback()
        +._twist_callback()
        +._twist_stamped_callback()
        +._check_velocity()
    }
    class StopPhaseHarness {
        +test_watchdog_stop_confirmation.py()
        +.__init__()
        +._readiness_snapshot()
        +.get_publishers_info_by_topic()
        +._stop_failure()
        +._publish_event()
        +.destroy_node()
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
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_cleanup.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_cleanup.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_lifecycle.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_lifecycle.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/launch/terrain.launch.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/launch/terrain.launch.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py)
- [/home/holetown/resource_aware_exploration/scripts/field/lane_drive_operator.py](file:///home/holetown/resource_aware_exploration/scripts/field/lane_drive_operator.py)
- [/home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py)
- [/home/holetown/resource_aware_exploration/scripts/hercules_teleop.py](file:///home/holetown/resource_aware_exploration/scripts/hercules_teleop.py)

## Audit Trail

- EXTRACTED: 450 (76%)
- INFERRED: 139 (24%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

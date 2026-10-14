# [FirstMotionWatchdog & StopPhaseHarness] Cluster

> 205 nodes · cohesion 0.02

## Key Concepts

- [test_watchdog_stop_confirmation.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L1) (36 connections)
- [FirstMotionWatchdog](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L666) (28 connections)
- [test_watchdog_lifecycle.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_lifecycle.py#L1) (20 connections)
- [._monitor_stop_phase()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L1517) (19 connections)
- [StopPhaseHarness](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L512) (18 connections)
- [command_evidence()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L47) (17 connections)
- [.destroy_node()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L589) (17 connections)
- [make_monitor()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_lifecycle.py#L97) (16 connections)
- [.poll()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/hercules_readonly.py#L44) (15 connections)
- [main()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py#L133) (15 connections)
- [.snapshot()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L310) (14 connections)
- [.publish()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py#L88) (14 connections)
- **Node** (13 connections)
- [FakeClient](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_lifecycle.py#L54) (13 connections)
- [FakeFuture](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_lifecycle.py#L24) (13 connections)
- [HerculesROSBridge](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_ros_bridge.py#L43) (12 connections)
- [._abort()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L1886) (12 connections)
- [._poll_entry()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L208) (12 connections)
- [LifecycleReadinessMonitor](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L99) (11 connections)
- [clients_with_completed_active_responses()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_lifecycle.py#L90) (11 connections)
- [HerculesUAVController](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_uav_controller.py#L26) (10 connections)
- [._publish_event()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L1982) (10 connections)
- [test_delayed_service_appearance_can_reach_active_before_deadline()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_lifecycle.py#L180) (10 connections)
- [test_pending_lost_response_expires_detaches_and_retries()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_lifecycle.py#L262) (10 connections)
- [._tick()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L1732) (9 connections)
- *... and 180 more nodes in this community*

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
    class LifecycleReadinessMonitor {
        +j100_first_motion_watchdog.py()
        +.__init__()
        +.poll()
        +._poll_entry()
        +._consume_response()
        +._has_fresh_active_response()
        +.initialization_timed_out()
        +.snapshot()
    }
    class FakeClient {
        +test_watchdog_lifecycle.py()
        +.__init__()
        +.service_is_ready()
        +.call_async()
        +.remove_pending_request()
    }
    class FakeFuture {
        +test_watchdog_lifecycle.py()
        +.__init__()
        +.done()
        +.cancelled()
        +.cancel()
        +.result()
        +.complete()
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

- [/home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js)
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
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/hercules_readonly.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/hercules_readonly.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py)
- [/home/holetown/resource_aware_exploration/scripts/field/lane_drive_operator.py](file:///home/holetown/resource_aware_exploration/scripts/field/lane_drive_operator.py)
- [/home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py)
- [/home/holetown/resource_aware_exploration/scripts/hercules_teleop.py](file:///home/holetown/resource_aware_exploration/scripts/hercules_teleop.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_paper_final_train.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_final_train.py)

## Audit Trail

- EXTRACTED: 684 (76%)
- INFERRED: 214 (24%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

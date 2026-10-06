# [ValueError & FirstMotionWatchdog] Cluster

> 111 nodes · cohesion 0.04

## Key Concepts

- **ValueError** (94 connections)
- [test_watchdog_stop_confirmation.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L1) (36 connections)
- [FirstMotionWatchdog](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L666) (28 connections)
- [._monitor_stop_phase()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L1517) (19 connections)
- [StopPhaseHarness](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L512) (18 connections)
- [j100_first_motion_watchdog.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L1) (17 connections)
- [command_evidence()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L47) (17 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py#L73) (15 connections)
- [._abort()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L1886) (12 connections)
- [._publish_event()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L1982) (10 connections)
- [._tick()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L1732) (9 connections)
- [observe_stop_command()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L140) (9 connections)
- [test_demo.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/tests/test_demo.py#L1) (7 connections)
- [.__init__()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L669) (7 connections)
- [odometry_evidence()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L112) (7 connections)
- [._check_velocity()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L1170) (6 connections)
- [.__init__()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L102) (6 connections)
- [validate_node_names()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L154) (6 connections)
- [decode_rgb()](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/capture_rgb.py#L13) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/capture_rgb.py#L27) (5 connections)
- [represent.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py#L1) (5 connections)
- [._begin_stop_phase()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L1422) (5 connections)
- [._odom_callback()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L1086) (5 connections)
- [._readiness_snapshot()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L1487) (5 connections)
- [._request_lifecycle_states()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L1455) (5 connections)
- *... and 86 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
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
    class LifecycleNodeReadiness {
        +j100_first_motion_watchdog.py()
    }
    class LifecycleReadinessStatus {
        +j100_first_motion_watchdog.py()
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

- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_lifecycle.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_lifecycle.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py)
- [/home/holetown/resource_aware_exploration/scripts/aerial_demo/capture_rgb.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/capture_rgb.py)
- [/home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py)
- [/home/holetown/resource_aware_exploration/scripts/aerial_demo/tests/test_demo.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/tests/test_demo.py)

## Audit Trail

- EXTRACTED: 391 (68%)
- INFERRED: 181 (32%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

# Community 1

> 46 nodes · cohesion 0.08

## Key Concepts

- [FirstMotionWatchdog](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L666) (28 connections)
- [j100_first_motion_watchdog.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L1) (17 connections)
- [._abort()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L1886) (12 connections)
- **ValueError** (10 connections)
- [._publish_event()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L1982) (9 connections)
- [._tick()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L1732) (9 connections)
- [.__init__()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L669) (7 connections)
- [._check_velocity()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L1170) (6 connections)
- [.__init__()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L102) (6 connections)
- [validate_node_names()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L154) (6 connections)
- [._begin_stop_phase()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L1422) (5 connections)
- [._odom_callback()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L1086) (5 connections)
- [._validate_configuration()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L1008) (5 connections)
- [normalize_namespace()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L143) (5 connections)
- [resolve_service_name()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L187) (5 connections)
- [.result()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_lifecycle.py#L44) (5 connections)
- [capture_terminal_quiescence_evidence()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L386) (4 connections)
- [._goal_status_callback()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L1334) (4 connections)
- [._stop_failure()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L1686) (4 connections)
- [LifecycleReadinessStatus](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L71) (4 connections)
- [update_stop_command_evidence()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L419) (4 connections)
- [._cancel_response()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L1946) (3 connections)
- [._check_stop_request_results()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L1703) (3 connections)
- [.destroy_node()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L998) (3 connections)
- [._manage_response()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L1967) (3 connections)
- *... and 21 more nodes in this community*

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
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_lifecycle.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_lifecycle.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py)

## Audit Trail

- EXTRACTED: 178 (84%)
- INFERRED: 33 (16%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
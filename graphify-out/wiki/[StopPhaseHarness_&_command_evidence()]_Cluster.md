# [StopPhaseHarness & command_evidence()] Cluster

> 45 nodes · cohesion 0.09

## Key Concepts

- [test_watchdog_stop_confirmation.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L1) (36 connections)
- [._monitor_stop_phase()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L1517) (19 connections)
- [StopPhaseHarness](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L512) (18 connections)
- [command_evidence()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L47) (17 connections)
- [observe_stop_command()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L140) (9 connections)
- [odometry_evidence()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L112) (7 connections)
- [test_downstream_never_zero_by_deadline_times_out()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L310) (5 connections)
- [test_exact_p1b_r01_timeline_confirms_stop_and_exits_zero()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L593) (5 connections)
- [evaluate_stop_commands()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L462) (4 connections)
- [evaluate_stop_odometry()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L602) (4 connections)
- [test_abort_stop_requires_fresh_upstream_zero_and_stays_abort()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L732) (4 connections)
- [test_downstream_deceleration_is_allowed_until_first_zero()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L274) (4 connections)
- [test_downstream_nonzero_after_qualifying_zero_is_sticky()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L294) (4 connections)
- [test_later_upstream_nonzero_is_sticky_and_aborts()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L261) (4 connections)
- [test_complete_correlated_evidence_emits_formal_normal_confirmation()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L678) (3 connections)
- [test_nonzero_downstream_command_requests_fail_safe_abort()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L695) (3 connections)
- [test_stale_downstream_command_requests_fail_safe_abort()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L705) (3 connections)
- [test_stale_odometry_requests_fail_safe_abort()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L717) (3 connections)
- [test_stop_evidence_failure_remains_latched_for_human_shutdown()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L751) (3 connections)
- [test_any_later_nonzero_command_invalidates_stop()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L251) (2 connections)
- [test_delayed_stationary_evidence_requires_full_continuous_hold()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L485) (2 connections)
- [test_downstream_preterminal_zero_is_not_accepted()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L361) (2 connections)
- [test_downstream_zero_deadline_boundary()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L380) (2 connections)
- [test_late_upstream_zero_does_not_erase_quiescence_snapshot()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L412) (2 connections)
- [test_later_continuous_zero_preserves_on_time_zero_evidence()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L395) (2 connections)
- *... and 20 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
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
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py)

## Audit Trail

- EXTRACTED: 165 (83%)
- INFERRED: 34 (17%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

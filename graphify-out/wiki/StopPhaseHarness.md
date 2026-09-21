# StopPhaseHarness

> God node · 18 connections · [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L512)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as StopPhaseHarness
    participant P1 as test_downstream_never_zero_by_deadline_times_out()
    participant P2 as ._monitor_stop_phase()
    participant P3 as ._publish_event()
    participant P4 as ._tick()
    participant P5 as ._readiness_snapshot()
    participant P6 as test_exact_p1b_r01_timeline_confirms_stop_and_exits_zero()
    participant P7 as ._stop_failure()
    participant P8 as evaluate_stop_commands()
    participant P9 as evaluate_stop_odometry()
    participant P10 as test_later_upstream_nonzero_is_sticky_and_aborts()
    participant P11 as test_downstream_deceleration_is_allowed_until_first_zero()
    participant P12 as test_downstream_nonzero_after_qualifying_zero_is_sticky()
    participant P13 as test_abort_stop_requires_fresh_upstream_zero_and_stays_abort()
    participant P14 as .get_publishers_info_by_topic()
    participant P15 as test_complete_correlated_evidence_emits_formal_normal_confirmation()
    participant P16 as test_nonzero_downstream_command_requests_fail_safe_abort()
    participant P17 as test_stale_downstream_command_requests_fail_safe_abort()
    participant P18 as test_stale_odometry_requests_fail_safe_abort()
    participant P19 as test_stop_evidence_failure_remains_latched_for_human_shutdown()
    participant P20 as .update()
    participant P21 as observe_stop_command()
    P0->>+ P1: calls
    P1-->>- P0: return
    P1->>+ P2: calls
    P2-->>- P1: return
    P2->>+ P3: calls
    P3-->>- P2: return
    P2->>+ P4: calls
    P4-->>- P2: return
    P2->>+ P5: calls
    P5-->>- P2: return
    P2->>+ P1: calls
    P1-->>- P2: return
    P2->>+ P6: calls
    P6-->>- P2: return
    P2->>+ P7: calls
    P7-->>- P2: return
    P2->>+ P8: calls
    P8-->>- P2: return
    P2->>+ P9: calls
    P9-->>- P2: return
    P2->>+ P10: calls
    P10-->>- P2: return
    P2->>+ P11: calls
    P11-->>- P2: return
    P2->>+ P12: calls
    P12-->>- P2: return
    P2->>+ P13: calls
    P13-->>- P2: return
    P2->>+ P14: calls
    P14-->>- P2: return
    P2->>+ P15: calls
    P15-->>- P2: return
    P2->>+ P16: calls
    P16-->>- P2: return
    P2->>+ P17: calls
    P17-->>- P2: return
    P2->>+ P18: calls
    P18-->>- P2: return
    P2->>+ P19: calls
    P19-->>- P2: return
    P1->>+ P0: calls
    P0-->>- P1: return
    P1->>+ P20: calls
    P20-->>- P1: return
    P1->>+ P21: calls
    P21-->>- P1: return
    P0->>+ P6: calls
    P6-->>- P0: return
    P0->>+ P10: calls
    P10-->>- P0: return
    P0->>+ P11: calls
    P11-->>- P0: return
    P0->>+ P12: calls
    P12-->>- P0: return
    P0->>+ P13: calls
    P13-->>- P0: return
    P0->>+ P15: calls
    P15-->>- P0: return
    P0->>+ P16: calls
    P16-->>- P0: return
    P0->>+ P17: calls
    P17-->>- P0: return
    P0->>+ P18: calls
    P18-->>- P0: return
    P0->>+ P19: calls
    P19-->>- P0: return
```

## Connections by Relation

### calls
- [[test_downstream_never_zero_by_deadline_times_out()]] `EXTRACTED`
- [[test_exact_p1b_r01_timeline_confirms_stop_and_exits_zero()]] `EXTRACTED`
- [[test_later_upstream_nonzero_is_sticky_and_aborts()]] `EXTRACTED`
- [[test_downstream_deceleration_is_allowed_until_first_zero()]] `EXTRACTED`
- [[test_downstream_nonzero_after_qualifying_zero_is_sticky()]] `EXTRACTED`
- [[test_abort_stop_requires_fresh_upstream_zero_and_stays_abort()]] `EXTRACTED`
- [[test_complete_correlated_evidence_emits_formal_normal_confirmation()]] `EXTRACTED`
- [[test_nonzero_downstream_command_requests_fail_safe_abort()]] `EXTRACTED`
- [[test_stale_downstream_command_requests_fail_safe_abort()]] `EXTRACTED`
- [[test_stale_odometry_requests_fail_safe_abort()]] `EXTRACTED`
- [[test_stop_evidence_failure_remains_latched_for_human_shutdown()]] `EXTRACTED`

### contains
- [[test_watchdog_stop_confirmation.py]] `EXTRACTED`

### method
- [[.destroy_node()]] `EXTRACTED`
- [[.get_publishers_info_by_topic()]] `EXTRACTED`
- [[.__init__()]] `EXTRACTED`
- [[._readiness_snapshot()]] `EXTRACTED`
- [[._stop_failure()]] `EXTRACTED`
- [[._publish_event()]] `EXTRACTED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

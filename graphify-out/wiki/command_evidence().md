# command_evidence()

> God node · 16 connections · [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L47)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as command_evidence()
    participant P1 as capture_terminal_quiescence_evidence()
    participant P2 as ._begin_stop_phase()
    participant P3 as ._abort()
    participant P4 as ._goal_status_callback()
    participant P5 as test_stop_phase_snapshots_quiescence_only_for_normal_terminal()
    participant P6 as evaluate_stop_commands()
    participant P7 as ._monitor_stop_phase()
    participant P8 as ._publish_event()
    participant P9 as ._tick()
    participant P10 as ._readiness_snapshot()
    participant P11 as test_exact_p1b_r01_timeline_confirms_stop_and_exits_zero()
    participant P12 as ._stop_failure()
    participant P13 as evaluate_stop_odometry()
    participant P14 as test_later_upstream_nonzero_is_sticky_and_aborts()
    participant P15 as test_downstream_deceleration_is_allowed_until_first_zero()
    participant P16 as test_downstream_nonzero_after_qualifying_zero_is_sticky()
    participant P17 as test_downstream_never_zero_by_deadline_times_out()
    participant P18 as test_abort_stop_requires_fresh_upstream_zero_and_stays_abort()
    participant P19 as .get_publishers_info_by_topic()
    participant P20 as test_complete_correlated_evidence_emits_formal_normal_confirmation()
    participant P21 as test_nonzero_downstream_command_requests_fail_safe_abort()
    participant P22 as test_stale_downstream_command_requests_fail_safe_abort()
    participant P23 as test_stale_odometry_requests_fail_safe_abort()
    participant P24 as test_stop_evidence_failure_remains_latched_for_human_shutdown()
    participant P25 as test_r01_upstream_silence_is_correlated_not_treated_as_stop_alone()
    participant P26 as test_unsafe_upstream_silence_times_out()
    participant P27 as test_upstream_quiescence_is_never_allowed_during_abort_stop()
    participant P28 as test_any_later_nonzero_command_invalidates_stop()
    participant P29 as test_normal_upstream_cannot_qualify_from_only_a_later_zero()
    participant P30 as test_stale_downstream_zero_evidence_is_explicitly_unsafe()
    participant P31 as test_downstream_preterminal_zero_is_not_accepted()
    participant P32 as test_downstream_zero_deadline_boundary()
    participant P33 as test_later_continuous_zero_preserves_on_time_zero_evidence()
    participant P34 as test_late_upstream_zero_does_not_erase_quiescence_snapshot()
    participant P35 as test_optional_direct_path_absent_with_no_sample_is_safe_inactive()
    participant P36 as test_optional_direct_path_with_publisher_requires_fresh_zero()
    participant P37 as test_optional_direct_path_retained_nonzero_cannot_fail_open()
    P0->>+ P1: calls
    P1-->>- P0: return
    P1->>+ P0: calls
    P0-->>- P1: return
    P1->>+ P2: calls
    P2-->>- P1: return
    P2->>+ P3: calls
    P3-->>- P2: return
    P2->>+ P4: calls
    P4-->>- P2: return
    P2->>+ P1: calls
    P1-->>- P2: return
    P2->>+ P5: calls
    P5-->>- P2: return
    P0->>+ P6: calls
    P6-->>- P0: return
    P6->>+ P7: calls
    P7-->>- P6: return
    P7->>+ P8: calls
    P8-->>- P7: return
    P7->>+ P9: calls
    P9-->>- P7: return
    P7->>+ P10: calls
    P10-->>- P7: return
    P7->>+ P11: calls
    P11-->>- P7: return
    P7->>+ P12: calls
    P12-->>- P7: return
    P7->>+ P6: calls
    P6-->>- P7: return
    P7->>+ P13: calls
    P13-->>- P7: return
    P7->>+ P14: calls
    P14-->>- P7: return
    P7->>+ P15: calls
    P15-->>- P7: return
    P7->>+ P16: calls
    P16-->>- P7: return
    P7->>+ P17: calls
    P17-->>- P7: return
    P7->>+ P18: calls
    P18-->>- P7: return
    P7->>+ P19: calls
    P19-->>- P7: return
    P7->>+ P20: calls
    P20-->>- P7: return
    P7->>+ P21: calls
    P21-->>- P7: return
    P7->>+ P22: calls
    P22-->>- P7: return
    P7->>+ P23: calls
    P23-->>- P7: return
    P7->>+ P24: calls
    P24-->>- P7: return
    P6->>+ P0: calls
    P0-->>- P6: return
    P0->>+ P25: calls
    P25-->>- P0: return
    P0->>+ P26: calls
    P26-->>- P0: return
    P0->>+ P27: calls
    P27-->>- P0: return
    P0->>+ P28: calls
    P28-->>- P0: return
    P0->>+ P29: calls
    P29-->>- P0: return
    P0->>+ P30: calls
    P30-->>- P0: return
    P0->>+ P31: calls
    P31-->>- P0: return
    P0->>+ P32: calls
    P32-->>- P0: return
    P0->>+ P33: calls
    P33-->>- P0: return
    P0->>+ P34: calls
    P34-->>- P0: return
    P0->>+ P35: calls
    P35-->>- P0: return
    P0->>+ P36: calls
    P36-->>- P0: return
    P0->>+ P37: calls
    P37-->>- P0: return
```

## Connections by Relation

### calls
- [[capture_terminal_quiescence_evidence()]] `INFERRED`
- [[evaluate_stop_commands()]] `INFERRED`
- [[test_r01_upstream_silence_is_correlated_not_treated_as_stop_alone()]] `EXTRACTED`
- [[test_unsafe_upstream_silence_times_out()]] `EXTRACTED`
- [[test_upstream_quiescence_is_never_allowed_during_abort_stop()]] `EXTRACTED`
- [[test_any_later_nonzero_command_invalidates_stop()]] `EXTRACTED`
- [[test_normal_upstream_cannot_qualify_from_only_a_later_zero()]] `EXTRACTED`
- [[test_stale_downstream_zero_evidence_is_explicitly_unsafe()]] `EXTRACTED`
- [[test_downstream_preterminal_zero_is_not_accepted()]] `EXTRACTED`
- [[test_downstream_zero_deadline_boundary()]] `EXTRACTED`
- [[test_later_continuous_zero_preserves_on_time_zero_evidence()]] `EXTRACTED`
- [[test_late_upstream_zero_does_not_erase_quiescence_snapshot()]] `EXTRACTED`
- [[test_optional_direct_path_absent_with_no_sample_is_safe_inactive()]] `EXTRACTED`
- [[test_optional_direct_path_with_publisher_requires_fresh_zero()]] `EXTRACTED`
- [[test_optional_direct_path_retained_nonzero_cannot_fail_open()]] `EXTRACTED`

### contains
- [[test_watchdog_stop_confirmation.py]] `EXTRACTED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
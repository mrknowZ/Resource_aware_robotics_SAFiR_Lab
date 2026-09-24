# StopPhaseHarness

> God node · 18 connections · [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L512)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as StopPhaseHarness
    participant P1 as test_downstream_never_zero_by_deadline_times_out()
    participant P2 as .update()
    participant P3 as load_dino_costmap()
    participant P4 as sha256()
    participant P5 as .drop_probe()
    participant P6 as command_evidence()
    participant P7 as make_monitor()
    participant P8 as main()
    participant P9 as self_test()
    participant P10 as inspect_bag()
    participant P11 as assess()
    participant P12 as odometry_evidence()
    participant P13 as .reset()
    participant P14 as write_report()
    participant P15 as main()
    participant P16 as test_view_ranking_projects_xy_not_yx()
    participant P17 as source_hashes()
    participant P18 as digest()
    participant P19 as main()
    participant P20 as main()
    participant P21 as state_worker()
    participant P22 as main()
    participant P23 as .__init__()
    participant P24 as style()
    participant P25 as style()
    participant P26 as imu_worker()
    participant P27 as poller()
    participant P28 as ._monitor_stop_phase()
    participant P29 as observe_stop_command()
    participant P30 as test_exact_p1b_r01_timeline_confirms_stop_and_exits_zero()
    participant P31 as test_later_upstream_nonzero_is_sticky_and_aborts()
    participant P32 as test_downstream_deceleration_is_allowed_until_first_zero()
    participant P33 as test_downstream_nonzero_after_qualifying_zero_is_sticky()
    participant P34 as test_abort_stop_requires_fresh_upstream_zero_and_stays_abort()
    participant P35 as test_complete_correlated_evidence_emits_formal_normal_confirmation()
    participant P36 as test_nonzero_downstream_command_requests_fail_safe_abort()
    participant P37 as test_stale_downstream_command_requests_fail_safe_abort()
    participant P38 as test_stale_odometry_requests_fail_safe_abort()
    participant P39 as test_stop_evidence_failure_remains_latched_for_human_shutdown()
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
    P2->>+ P1: calls
    P1-->>- P2: return
    P2->>+ P19: calls
    P19-->>- P2: return
    P2->>+ P20: calls
    P20-->>- P2: return
    P2->>+ P21: calls
    P21-->>- P2: return
    P2->>+ P22: calls
    P22-->>- P2: return
    P2->>+ P23: calls
    P23-->>- P2: return
    P2->>+ P24: calls
    P24-->>- P2: return
    P2->>+ P25: calls
    P25-->>- P2: return
    P2->>+ P26: calls
    P26-->>- P2: return
    P2->>+ P27: calls
    P27-->>- P2: return
    P1->>+ P28: calls
    P28-->>- P1: return
    P1->>+ P0: calls
    P0-->>- P1: return
    P1->>+ P29: calls
    P29-->>- P1: return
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
    P0->>+ P38: calls
    P38-->>- P0: return
    P0->>+ P39: calls
    P39-->>- P0: return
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

# make_monitor()

> God node · 15 connections · [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_lifecycle.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_lifecycle.py#L97)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as make_monitor()
    participant P1 as clients_with_completed_active_responses()
    participant P2 as FakeClient
    participant P3 as test_delayed_service_appearance_can_reach_active_before_deadline()
    participant P4 as test_pending_lost_response_expires_detaches_and_retries()
    participant P5 as test_failed_response_is_retried_and_can_recover_before_timeout()
    participant P6 as test_temporarily_unavailable_service_is_discovering_not_error()
    participant P7 as test_request_creation_failure_is_error_and_names_exact_blocker()
    participant P8 as test_one_inactive_node_blocks_readiness_with_exact_detail()
    participant P9 as test_malformed_or_failed_response_is_error()
    participant P10 as .snapshot()
    participant P11 as FakeFuture
    participant P12 as .poll()
    participant P13 as .initialization_timed_out()
    participant P14 as lifecycle_response()
    participant P15 as .complete()
    participant P16 as completed_response()
    participant P17 as LifecycleReadinessMonitor
    participant P18 as test_all_required_nodes_active_makes_lifecycle_ready()
    participant P19 as test_initialization_timeout_uses_monotonic_boundary()
    participant P20 as test_active_response_becomes_blocking_when_stale()
    participant P21 as test_lifecycle_manager_is_excluded_from_required_nodes()
    participant P22 as test_namespaced_service_resolution_is_canonical()
    P0->>+ P1: calls
    P1-->>- P0: return
    P1->>+ P0: calls
    P0-->>- P1: return
    P1->>+ P2: calls
    P2-->>- P1: return
    P2->>+ P1: calls
    P1-->>- P2: return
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
    P1->>+ P3: calls
    P3-->>- P1: return
    P3->>+ P0: calls
    P0-->>- P3: return
    P3->>+ P10: calls
    P10-->>- P3: return
    P3->>+ P11: calls
    P11-->>- P3: return
    P3->>+ P2: calls
    P2-->>- P3: return
    P3->>+ P1: calls
    P1-->>- P3: return
    P3->>+ P12: calls
    P12-->>- P3: return
    P3->>+ P13: calls
    P13-->>- P3: return
    P3->>+ P14: calls
    P14-->>- P3: return
    P3->>+ P15: calls
    P15-->>- P3: return
    P1->>+ P4: calls
    P4-->>- P1: return
    P1->>+ P16: calls
    P16-->>- P1: return
    P1->>+ P5: calls
    P5-->>- P1: return
    P1->>+ P6: calls
    P6-->>- P1: return
    P1->>+ P7: calls
    P7-->>- P1: return
    P1->>+ P8: calls
    P8-->>- P1: return
    P1->>+ P9: calls
    P9-->>- P1: return
    P0->>+ P17: calls
    P17-->>- P0: return
    P0->>+ P3: calls
    P3-->>- P0: return
    P0->>+ P4: calls
    P4-->>- P0: return
    P0->>+ P5: calls
    P5-->>- P0: return
    P0->>+ P6: calls
    P6-->>- P0: return
    P0->>+ P7: calls
    P7-->>- P0: return
    P0->>+ P8: calls
    P8-->>- P0: return
    P0->>+ P9: calls
    P9-->>- P0: return
    P0->>+ P18: calls
    P18-->>- P0: return
    P0->>+ P19: calls
    P19-->>- P0: return
    P0->>+ P20: calls
    P20-->>- P0: return
    P0->>+ P21: calls
    P21-->>- P0: return
    P0->>+ P22: calls
    P22-->>- P0: return
```

## Connections by Relation

### calls
- [[clients_with_completed_active_responses()]] `EXTRACTED`
- [[LifecycleReadinessMonitor]] `INFERRED`
- [[test_delayed_service_appearance_can_reach_active_before_deadline()]] `EXTRACTED`
- [[test_pending_lost_response_expires_detaches_and_retries()]] `EXTRACTED`
- [[test_failed_response_is_retried_and_can_recover_before_timeout()]] `EXTRACTED`
- [[test_temporarily_unavailable_service_is_discovering_not_error()]] `EXTRACTED`
- [[test_request_creation_failure_is_error_and_names_exact_blocker()]] `EXTRACTED`
- [[test_one_inactive_node_blocks_readiness_with_exact_detail()]] `EXTRACTED`
- [[test_malformed_or_failed_response_is_error()]] `EXTRACTED`
- [[test_all_required_nodes_active_makes_lifecycle_ready()]] `EXTRACTED`
- [[test_initialization_timeout_uses_monotonic_boundary()]] `EXTRACTED`
- [[test_active_response_becomes_blocking_when_stale()]] `EXTRACTED`
- [[test_lifecycle_manager_is_excluded_from_required_nodes()]] `EXTRACTED`
- [[test_namespaced_service_resolution_is_canonical()]] `EXTRACTED`

### contains
- [[test_watchdog_lifecycle.py]] `EXTRACTED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
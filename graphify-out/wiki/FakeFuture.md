# FakeFuture

> God node · 13 connections · [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_lifecycle.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_lifecycle.py#L24)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as FakeFuture
    participant P1 as test_delayed_service_appearance_can_reach_active_before_deadline()
    participant P2 as make_monitor()
    participant P3 as clients_with_completed_active_responses()
    participant P4 as LifecycleReadinessMonitor
    participant P5 as test_pending_lost_response_expires_detaches_and_retries()
    participant P6 as test_failed_response_is_retried_and_can_recover_before_timeout()
    participant P7 as test_temporarily_unavailable_service_is_discovering_not_error()
    participant P8 as test_request_creation_failure_is_error_and_names_exact_blocker()
    participant P9 as test_one_inactive_node_blocks_readiness_with_exact_detail()
    participant P10 as test_malformed_or_failed_response_is_error()
    participant P11 as test_all_required_nodes_active_makes_lifecycle_ready()
    participant P12 as test_initialization_timeout_uses_monotonic_boundary()
    participant P13 as test_active_response_becomes_blocking_when_stale()
    participant P14 as test_lifecycle_manager_is_excluded_from_required_nodes()
    participant P15 as test_namespaced_service_resolution_is_canonical()
    participant P16 as .snapshot()
    participant P17 as FakeClient
    participant P18 as .poll()
    participant P19 as .initialization_timed_out()
    participant P20 as lifecycle_response()
    participant P21 as .complete()
    participant P22 as completed_response()
    participant P23 as .call_async()
    P0->>+ P1: calls
    P1-->>- P0: return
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
    P1->>+ P16: calls
    P16-->>- P1: return
    P1->>+ P0: calls
    P0-->>- P1: return
    P1->>+ P17: calls
    P17-->>- P1: return
    P1->>+ P3: calls
    P3-->>- P1: return
    P1->>+ P18: calls
    P18-->>- P1: return
    P1->>+ P19: calls
    P19-->>- P1: return
    P1->>+ P20: calls
    P20-->>- P1: return
    P1->>+ P21: calls
    P21-->>- P1: return
    P0->>+ P5: calls
    P5-->>- P0: return
    P0->>+ P22: calls
    P22-->>- P0: return
    P0->>+ P6: calls
    P6-->>- P0: return
    P0->>+ P23: calls
    P23-->>- P0: return
```

## Connections by Relation

### calls
- [[test_delayed_service_appearance_can_reach_active_before_deadline()]] `EXTRACTED`
- [[test_pending_lost_response_expires_detaches_and_retries()]] `EXTRACTED`
- [[completed_response()]] `EXTRACTED`
- [[test_failed_response_is_retried_and_can_recover_before_timeout()]] `EXTRACTED`
- [[.call_async()]] `EXTRACTED`

### contains
- [[test_watchdog_lifecycle.py]] `EXTRACTED`

### method
- [[.result()]] `EXTRACTED`
- [[.done()]] `EXTRACTED`
- [[.cancelled()]] `EXTRACTED`
- [[.cancel()]] `EXTRACTED`
- [[.complete()]] `EXTRACTED`
- [[.__init__()]] `EXTRACTED`

### rationale_for
- [[Small Humble-like future whose cancelled state is not done.]] `EXTRACTED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
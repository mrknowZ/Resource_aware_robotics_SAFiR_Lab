# FirstMotionWatchdog

> God node · 28 connections · [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L666)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as FirstMotionWatchdog
    participant P1 as main()
    participant P2 as .destroy_node()
    participant P3 as watchdog_node()
    participant P4 as .destroy_node()
    participant P5 as main()
    participant P6 as main()
    participant P7 as live_probe()
    participant P8 as main()
    participant P9 as main()
    participant P10 as main()
    participant P11 as main()
    participant P12 as main()
    participant P13 as main()
    participant P14 as main()
    participant P15 as mapper()
    participant P16 as test_subscription_ownership_and_normal_cleanup()
    participant P17 as test_cleanup_called_twice_destroys_base_node_once()
    participant P18 as test_node_cleanup_after_context_shutdown()
    participant P19 as test_node_destruction_after_subscription_cleanup()
    P0->>+ P1: calls
    P1-->>- P0: return
    P1->>+ P0: calls
    P0-->>- P1: return
    P1->>+ P2: calls
    P2-->>- P1: return
    P2->>+ P1: calls
    P1-->>- P2: return
    P0->>+ P3: calls
    P3-->>- P0: return
    P3->>+ P0: calls
    P0-->>- P3: return
    P3->>+ P4: calls
    P4-->>- P3: return
    P4->>+ P5: calls
    P5-->>- P4: return
    P4->>+ P6: calls
    P6-->>- P4: return
    P4->>+ P7: calls
    P7-->>- P4: return
    P4->>+ P8: calls
    P8-->>- P4: return
    P4->>+ P9: calls
    P9-->>- P4: return
    P4->>+ P10: calls
    P10-->>- P4: return
    P4->>+ P11: calls
    P11-->>- P4: return
    P4->>+ P12: calls
    P12-->>- P4: return
    P4->>+ P13: calls
    P13-->>- P4: return
    P4->>+ P3: calls
    P3-->>- P4: return
    P4->>+ P14: calls
    P14-->>- P4: return
    P4->>+ P15: calls
    P15-->>- P4: return
    P4->>+ P16: calls
    P16-->>- P4: return
    P4->>+ P17: calls
    P17-->>- P4: return
    P4->>+ P18: calls
    P18-->>- P4: return
    P4->>+ P19: calls
    P19-->>- P4: return
```

## Connections by Relation

### calls
- [[main()]] `EXTRACTED`
- [[watchdog_node()]] `INFERRED`

### contains
- [[j100_first_motion_watchdog.py]] `EXTRACTED`

### inherits
- [[Node]] `EXTRACTED`

### method
- [[._monitor_stop_phase()]] `EXTRACTED`
- [[._abort()]] `EXTRACTED`
- [[._publish_event()]] `EXTRACTED`
- [[._tick()]] `EXTRACTED`
- [[.__init__()]] `EXTRACTED`
- [[._check_velocity()]] `EXTRACTED`
- [[._validate_configuration()]] `EXTRACTED`
- [[._odom_callback()]] `EXTRACTED`
- [[._begin_stop_phase()]] `EXTRACTED`
- [[._request_lifecycle_states()]] `EXTRACTED`
- [[._readiness_snapshot()]] `EXTRACTED`
- [[._goal_status_callback()]] `EXTRACTED`
- [[._stop_failure()]] `EXTRACTED`
- [[.destroy_node()]] `EXTRACTED`
- [[._twist_callback()]] `EXTRACTED`
- [[._refresh_endpoint_state()]] `EXTRACTED`
- [[._check_stop_request_results()]] `EXTRACTED`
- [[._cancel_response()]] `EXTRACTED`
- [[._manage_response()]] `EXTRACTED`
- [[._parameter()]] `EXTRACTED`

### rationale_for
- [[Observe the approved first-motion envelope and request a safe abort.]] `EXTRACTED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

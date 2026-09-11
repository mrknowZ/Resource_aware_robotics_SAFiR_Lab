# main()

> God node · 13 connections · [/home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/one_goal_supervisor.py](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/one_goal_supervisor.py#L347)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as main()
    participant P1 as Supervisor
    participant P2 as str
    participant P3 as ._poll_entry()
    participant P4 as .poll()
    participant P5 as ._consume_response()
    participant P6 as .service_is_ready()
    participant P7 as .call_async()
    participant P8 as .done()
    participant P9 as _mark_error()
    participant P10 as .cancelled()
    participant P11 as ._has_fresh_active_response()
    participant P12 as .remove_pending_request()
    participant P13 as .cancel()
    participant P14 as main()
    participant P15 as main()
    participant P16 as ._check_velocity()
    participant P17 as import_skeletal_source()
    participant P18 as collect_report()
    participant P19 as .takeoff_callback()
    participant P20 as main()
    participant P21 as .takeoff_cb()
    participant P22 as .land_cb()
    participant P23 as .land_callback()
    participant P24 as .destroy_node()
    participant P25 as ._latch_abort()
    participant P26 as .result()
    participant P27 as .current_pose()
    participant P28 as spin_until()
    participant P29 as .check_motion_health()
    participant P30 as close()
    participant P31 as .request_cancel_if_needed()
    P0->>+ P1: calls
    P1-->>- P0: return
    P1->>+ P0: calls
    P0-->>- P1: return
    P0->>+ P2: calls
    P2-->>- P0: return
    P2->>+ P0: calls
    P0-->>- P2: return
    P2->>+ P3: calls
    P3-->>- P2: return
    P3->>+ P2: calls
    P2-->>- P3: return
    P3->>+ P4: calls
    P4-->>- P3: return
    P3->>+ P5: calls
    P5-->>- P3: return
    P3->>+ P6: calls
    P6-->>- P3: return
    P3->>+ P7: calls
    P7-->>- P3: return
    P3->>+ P8: calls
    P8-->>- P3: return
    P3->>+ P9: calls
    P9-->>- P3: return
    P3->>+ P10: calls
    P10-->>- P3: return
    P3->>+ P11: calls
    P11-->>- P3: return
    P3->>+ P12: calls
    P12-->>- P3: return
    P3->>+ P13: calls
    P13-->>- P3: return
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
    P2->>+ P5: calls
    P5-->>- P2: return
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
    P0->>+ P24: calls
    P24-->>- P0: return
    P0->>+ P25: calls
    P25-->>- P0: return
    P0->>+ P26: calls
    P26-->>- P0: return
    P0->>+ P8: calls
    P8-->>- P0: return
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
```

## Connections by Relation

### calls
- [[Supervisor]] `EXTRACTED`
- [[str]] `INFERRED`
- [[.destroy_node()]] `INFERRED`
- [[._latch_abort()]] `EXTRACTED`
- [[.result()]] `INFERRED`
- [[.done()]] `INFERRED`
- [[.current_pose()]] `EXTRACTED`
- [[spin_until()]] `EXTRACTED`
- [[.check_motion_health()]] `EXTRACTED`
- [[close()]] `INFERRED`
- [[.request_cancel_if_needed()]] `EXTRACTED`

### contains
- [[one_goal_supervisor.py]] `EXTRACTED`
- [[one_goal_supervisor.py]] `EXTRACTED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
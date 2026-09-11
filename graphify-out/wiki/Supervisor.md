# Supervisor

> God node · 18 connections · [/home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/one_goal_supervisor.py](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/one_goal_supervisor.py#L68)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as Supervisor
    participant P1 as main()
    participant P2 as str
    participant P3 as ._poll_entry()
    participant P4 as main()
    participant P5 as main()
    participant P6 as ._check_velocity()
    participant P7 as import_skeletal_source()
    participant P8 as collect_report()
    participant P9 as ._consume_response()
    participant P10 as .takeoff_callback()
    participant P11 as main()
    participant P12 as .takeoff_cb()
    participant P13 as .land_cb()
    participant P14 as .land_callback()
    participant P15 as .destroy_node()
    participant P16 as ._latch_abort()
    participant P17 as .result()
    participant P18 as .done()
    participant P19 as .current_pose()
    participant P20 as spin_until()
    participant P21 as .check_motion_health()
    participant P22 as close()
    participant P23 as .request_cancel_if_needed()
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
    P1->>+ P15: calls
    P15-->>- P1: return
    P1->>+ P16: calls
    P16-->>- P1: return
    P1->>+ P17: calls
    P17-->>- P1: return
    P1->>+ P18: calls
    P18-->>- P1: return
    P1->>+ P19: calls
    P19-->>- P1: return
    P1->>+ P20: calls
    P20-->>- P1: return
    P1->>+ P21: calls
    P21-->>- P1: return
    P1->>+ P22: calls
    P22-->>- P1: return
    P1->>+ P23: calls
    P23-->>- P1: return
```

## Connections by Relation

### calls
- [[main()]] `EXTRACTED`

### contains
- [[one_goal_supervisor.py]] `EXTRACTED`
- [[one_goal_supervisor.py]] `EXTRACTED`

### inherits
- [[Node]] `EXTRACTED`

### method
- [[._latch_abort()]] `EXTRACTED`
- [[._record_twist()]] `EXTRACTED`
- [[.__init__()]] `EXTRACTED`
- [[._on_twist()]] `EXTRACTED`
- [[.current_pose()]] `EXTRACTED`
- [[.check_motion_health()]] `EXTRACTED`
- [[._freshness_callback()]] `EXTRACTED`
- [[._on_filtered_odom()]] `EXTRACTED`
- [[._on_controller_output()]] `EXTRACTED`
- [[._on_watchdog_event()]] `EXTRACTED`
- [[.request_cancel_if_needed()]] `EXTRACTED`
- [[._on_map()]] `EXTRACTED`
- [[._on_plan()]] `EXTRACTED`
- [[._on_feedback()]] `EXTRACTED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
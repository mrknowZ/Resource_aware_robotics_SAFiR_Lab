# SpawnGuard

> God node · 22 connections · [/home/holetown/resource_aware_exploration/scripts/spawn_guard.py](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L698)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as SpawnGuard
    participant P1 as main()
    participant P2 as .run()
    participant P3 as str
    participant P4 as .run_cli()
    participant P5 as .sample()
    participant P6 as .guard_vehicle()
    participant P7 as .place()
    participant P8 as .arrest_all()
    participant P9 as .note()
    participant P10 as .connect()
    participant P11 as .check_budget()
    participant P12 as .final_verify()
    participant P13 as _run_cli()
    participant P14 as .release()
    participant P15 as run_checked()
    participant P16 as _get_git_commit()
    participant P17 as self_test()
    participant P18 as build_config()
    participant P19 as _install_signal_handlers()
    participant P20 as print_plan()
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
    P2->>+ P1: calls
    P1-->>- P2: return
    P2->>+ P14: calls
    P14-->>- P2: return
    P2->>+ P15: calls
    P15-->>- P2: return
    P2->>+ P16: calls
    P16-->>- P2: return
    P1->>+ P17: calls
    P17-->>- P1: return
    P1->>+ P18: calls
    P18-->>- P1: return
    P1->>+ P19: calls
    P19-->>- P1: return
    P1->>+ P20: calls
    P20-->>- P1: return
```

## Connections by Relation

### calls
- [[main()]] `EXTRACTED`

### contains
- [[spawn_guard.py]] `EXTRACTED`

### method
- [[.drop_probe()]] `EXTRACTED`
- [[.run()]] `EXTRACTED`
- [[.measure_ground()]] `EXTRACTED`
- [[.escape_latch()]] `EXTRACTED`
- [[.guard_vehicle()]] `EXTRACTED`
- [[.note()]] `EXTRACTED`
- [[.arrest_all()]] `EXTRACTED`
- [[.takeoff_drone()]] `EXTRACTED`
- [[.check_budget()]] `EXTRACTED`
- [[.connect()]] `EXTRACTED`
- [[.final_verify()]] `EXTRACTED`
- [[.vnote()]] `EXTRACTED`
- [[.confirm_hover()]] `EXTRACTED`
- [[.hold()]] `EXTRACTED`
- [[.make_vehicle()]] `EXTRACTED`
- [[.prepare()]] `EXTRACTED`
- [[.park_car()]] `EXTRACTED`
- [[.confirm()]] `EXTRACTED`
- [[.__init__()]] `EXTRACTED`
- [[.budget_left()]] `EXTRACTED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

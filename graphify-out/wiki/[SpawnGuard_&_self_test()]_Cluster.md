# [SpawnGuard & self_test()] Cluster

> 104 nodes · cohesion 0.04

## Key Concepts

- [.update()](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L321) (63 connections)
- [SpawnGuard](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L698) (22 connections)
- [spawn_guard.py](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L1) (20 connections)
- [.drop_probe()](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L839) (17 connections)
- [.measure_ground()](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L945) (15 connections)
- [self_test()](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L1490) (13 connections)
- [.run()](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L1361) (13 connections)
- [Vehicle](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L508) (13 connections)
- [.sample()](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L527) (13 connections)
- [inspect_bag()](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py#L35) (12 connections)
- [.escape_latch()](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L1065) (12 connections)
- [.guard_vehicle()](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L1239) (12 connections)
- [.place()](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L553) (12 connections)
- [.arrest_all()](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L796) (11 connections)
- [.note()](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L712) (11 connections)
- [.takeoff_drone()](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L1127) (11 connections)
- [classify_step()](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L278) (10 connections)
- [.check_budget()](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L723) (10 connections)
- [.connect()](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L728) (10 connections)
- [.final_verify()](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L1323) (8 connections)
- [.advance()](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L491) (8 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L1645) (7 connections)
- [SettleTracker](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L310) (7 connections)
- [.confirm_hover()](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L1189) (7 connections)
- [.vnote()](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L716) (7 connections)
- *... and 79 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Aborted {
        +spawn_guard.py()
    }
    class Config {
        +spawn_guard.py()
        +.tolerances()
    }
    class EnvError {
        +spawn_guard.py()
    }
    class Sample {
        +spawn_guard.py()
        +.contact_age()
    }
    class SettleTracker {
        +spawn_guard.py()
        +.__init__()
        +.reset()
        +.update()
    }
    class SpawnGuard {
        +spawn_guard.py()
        +.__init__()
        +.note()
        +.vnote()
        +.budget_left()
        +.check_budget()
        +.connect()
        +.make_vehicle()
        +.arrest_all()
        +.prepare()
    }
    class Stepper {
        +spawn_guard.py()
        +.__init__()
        +.advance()
        +.release()
    }
    class Tolerances {
        +spawn_guard.py()
    }
    class Vehicle {
        +spawn_guard.py()
        +.__init__()
        +.sim_time()
        +.sample()
        +._quat_yaw_only()
        +.place()
        +.zero_velocity()
        +.clamp_descent()
        +.make_passive()
        +.release_controls()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/ml/data_readiness/audit.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py)
- [/home/holetown/resource_aware_exploration/ml/data_readiness/tests/test_audit.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/tests/test_audit.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_registration_check.py](file:///home/holetown/resource_aware_exploration/scripts/pc_registration_check.py)
- [/home/holetown/resource_aware_exploration/scripts/spawn_guard.py](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py)
- [/home/holetown/resource_aware_exploration/scripts/verify_control_clock.py](file:///home/holetown/resource_aware_exploration/scripts/verify_control_clock.py)

## Audit Trail

- EXTRACTED: 448 (82%)
- INFERRED: 100 (18%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

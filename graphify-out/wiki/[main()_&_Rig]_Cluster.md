# [main() & Rig] Cluster

> 62 nodes · cohesion 0.07

## Key Concepts

- [main()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L455) (18 connections)
- [Rig](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L137) (16 connections)
- [log()](file:///home/holetown/resource_aware_exploration/scripts/test_husky_physics.py#L42) (14 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/tt_capture_run.py#L61) (13 connections)
- [.husky()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L144) (11 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/ue54_parity_probe.py#L55) (10 connections)
- [.place()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L240) (9 connections)
- [.rescue()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L164) (9 connections)
- [unreal_create_validation_map.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_create_validation_map.py#L1) (8 connections)
- [.ensure_airborne()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L178) (8 connections)
- [run_route_session.py](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L1) (7 connections)
- [Planner](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L72) (7 connections)
- [.plan()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L98) (7 connections)
- [require()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_create_validation_map.py#L31) (7 connections)
- [main()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_validate_j100.py#L58) (7 connections)
- [unreal_validate_j100.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_validate_j100.py#L1) (6 connections)
- [check_run()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L394) (6 connections)
- [.drive_to()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L333) (6 connections)
- [.glide()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L148) (6 connections)
- [write_report()](file:///home/holetown/resource_aware_exploration/scripts/ue54_parity_probe.py#L119) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_create_validation_map.py#L182) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/drone_up.py#L42) (5 connections)
- [unreal_create_rough_demo.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/uav_husky/tools/unreal_create_rough_demo.py#L1) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/husky_turn.py#L46) (5 connections)
- [create_map()](file:///home/holetown/resource_aware_exploration/simulation/hercules/uav_husky/tools/unreal_create_rough_demo.py#L45) (5 connections)
- *... and 37 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Planner {
        +run_route_session.py()
        +.__init__()
        +.cell()
        +.world()
        +.free_line()
        +.plan()
    }
    class Rig {
        +run_route_session.py()
        +.__init__()
        +.husky()
        +.glide()
        +.rescue()
        +.ensure_airborne()
        +.ground_under_drone()
        +.place()
        +.stop()
        +.drive_to()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/scripts/drone_up.py](file:///home/holetown/resource_aware_exploration/scripts/drone_up.py)
- [/home/holetown/resource_aware_exploration/scripts/husky_turn.py](file:///home/holetown/resource_aware_exploration/scripts/husky_turn.py)
- [/home/holetown/resource_aware_exploration/scripts/run_route_session.py](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py)
- [/home/holetown/resource_aware_exploration/scripts/test_husky_physics.py](file:///home/holetown/resource_aware_exploration/scripts/test_husky_physics.py)
- [/home/holetown/resource_aware_exploration/scripts/tt_capture_run.py](file:///home/holetown/resource_aware_exploration/scripts/tt_capture_run.py)
- [/home/holetown/resource_aware_exploration/scripts/ue54_parity_probe.py](file:///home/holetown/resource_aware_exploration/scripts/ue54_parity_probe.py)
- [/home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_create_validation_map.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_create_validation_map.py)
- [/home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_validate_j100.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_validate_j100.py)
- [/home/holetown/resource_aware_exploration/simulation/hercules/uav_husky/tools/unreal_create_rough_demo.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/uav_husky/tools/unreal_create_rough_demo.py)

## Audit Trail

- EXTRACTED: 220 (73%)
- INFERRED: 82 (27%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

# [Rig & main()] Cluster

> 74 nodes · cohesion 0.06

## Key Concepts

- [Rig](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L124) (16 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L396) (14 connections)
- [tt_probe.py](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L1) (11 connections)
- [.husky()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L131) (11 connections)
- [log()](file:///home/holetown/resource_aware_exploration/scripts/test_husky_physics.py#L37) (11 connections)
- [.place()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L210) (9 connections)
- [unreal_create_validation_map.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_create_validation_map.py#L1) (8 connections)
- [.rescue()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L151) (8 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/tt_capture_run.py#L48) (8 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/ue54_parity_probe.py#L50) (8 connections)
- [Planner](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L61) (7 connections)
- [.ensure_airborne()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L165) (7 connections)
- [require()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_create_validation_map.py#L31) (7 connections)
- [run_route_session.py](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L1) (6 connections)
- [.drive_to()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L281) (6 connections)
- [.glide()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L135) (6 connections)
- [drive()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L152) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L234) (6 connections)
- [move_drone()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L68) (6 connections)
- [photo()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L116) (6 connections)
- [write_report()](file:///home/holetown/resource_aware_exploration/scripts/ue54_parity_probe.py#L113) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_create_validation_map.py#L182) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/drone_up.py#L42) (5 connections)
- [unreal_create_rough_demo.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/uav_husky/tools/unreal_create_rough_demo.py#L1) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/husky_turn.py#L46) (5 connections)
- *... and 49 more nodes in this community*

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
- [/home/holetown/resource_aware_exploration/scripts/tt_probe.py](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py)
- [/home/holetown/resource_aware_exploration/scripts/ue54_parity_probe.py](file:///home/holetown/resource_aware_exploration/scripts/ue54_parity_probe.py)
- [/home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_create_validation_map.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_create_validation_map.py)
- [/home/holetown/resource_aware_exploration/simulation/hercules/uav_husky/tools/unreal_create_rough_demo.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/uav_husky/tools/unreal_create_rough_demo.py)

## Audit Trail

- EXTRACTED: 264 (79%)
- INFERRED: 69 (21%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

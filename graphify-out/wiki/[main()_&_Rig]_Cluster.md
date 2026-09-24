# [main() & Rig] Cluster

> 44 nodes · cohesion 0.10

## Key Concepts

- [main()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L393) (14 connections)
- [Rig](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L124) (11 connections)
- [log()](file:///home/holetown/resource_aware_exploration/scripts/test_husky_physics.py#L37) (9 connections)
- [unreal_create_validation_map.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_create_validation_map.py#L1) (8 connections)
- [.husky()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L131) (8 connections)
- [.place()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L210) (8 connections)
- [Planner](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L61) (7 connections)
- [.rescue()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L151) (7 connections)
- [require()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_create_validation_map.py#L31) (7 connections)
- [run_route_session.py](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L1) (6 connections)
- [.drive_to()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L281) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_create_validation_map.py#L182) (6 connections)
- [unreal_create_rough_demo.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/uav_husky/tools/unreal_create_rough_demo.py#L1) (5 connections)
- [.plan()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L87) (5 connections)
- [.ensure_airborne()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L165) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/test_husky_physics.py#L89) (5 connections)
- [create_map()](file:///home/holetown/resource_aware_exploration/simulation/hercules/uav_husky/tools/unreal_create_rough_demo.py#L45) (5 connections)
- [require()](file:///home/holetown/resource_aware_exploration/simulation/hercules/uav_husky/tools/unreal_create_rough_demo.py#L19) (5 connections)
- [create_map()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_create_validation_map.py#L59) (5 connections)
- [test_husky_physics.py](file:///home/holetown/resource_aware_exploration/scripts/test_husky_physics.py#L1) (4 connections)
- [.free_line()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L77) (4 connections)
- [.glide()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L135) (4 connections)
- [mesh_actor()](file:///home/holetown/resource_aware_exploration/simulation/hercules/uav_husky/tools/unreal_create_rough_demo.py#L33) (4 connections)
- [spawn()](file:///home/holetown/resource_aware_exploration/simulation/hercules/uav_husky/tools/unreal_create_rough_demo.py#L24) (4 connections)
- [spawn()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_create_validation_map.py#L36) (4 connections)
- *... and 19 more nodes in this community*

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

- [/home/holetown/resource_aware_exploration/scripts/run_route_session.py](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py)
- [/home/holetown/resource_aware_exploration/scripts/test_husky_physics.py](file:///home/holetown/resource_aware_exploration/scripts/test_husky_physics.py)
- [/home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_create_validation_map.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_create_validation_map.py)
- [/home/holetown/resource_aware_exploration/simulation/hercules/uav_husky/tools/unreal_create_rough_demo.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/uav_husky/tools/unreal_create_rough_demo.py)

## Audit Trail

- EXTRACTED: 176 (90%)
- INFERRED: 20 (10%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

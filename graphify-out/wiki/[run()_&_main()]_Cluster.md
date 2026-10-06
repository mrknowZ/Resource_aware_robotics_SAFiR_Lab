# [run() & main()] Cluster

> 77 nodes · cohesion 0.05

## Key Concepts

- [run()](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_drone_lane.py#L27) (25 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L443) (17 connections)
- [Rig](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L125) (16 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/tt_capture_run.py#L61) (13 connections)
- [log()](file:///home/holetown/resource_aware_exploration/scripts/test_husky_physics.py#L37) (12 connections)
- [sim_status.py](file:///home/holetown/resource_aware_exploration/scripts/sim_status.py#L1) (11 connections)
- [.husky()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L132) (11 connections)
- [.place()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L228) (9 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/ue54_parity_probe.py#L50) (9 connections)
- [unreal_create_validation_map.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_create_validation_map.py#L1) (8 connections)
- [.rescue()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L152) (8 connections)
- [Planner](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L62) (7 connections)
- [.ensure_airborne()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L166) (7 connections)
- [require()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_create_validation_map.py#L31) (7 connections)
- [run_route_session.py](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L1) (6 connections)
- [check_run()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L382) (6 connections)
- [.drive_to()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L321) (6 connections)
- [.glide()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L136) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/sim_status.py#L316) (6 connections)
- [query_sim()](file:///home/holetown/resource_aware_exploration/scripts/sim_status.py#L143) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/test_husky_physics.py#L89) (6 connections)
- [write_report()](file:///home/holetown/resource_aware_exploration/scripts/ue54_parity_probe.py#L113) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_create_validation_map.py#L182) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/capture_landscape_runs.py#L79) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/drone_up.py#L42) (5 connections)
- *... and 52 more nodes in this community*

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

- [/home/holetown/resource_aware_exploration/scripts/capture_landscape_runs.py](file:///home/holetown/resource_aware_exploration/scripts/capture_landscape_runs.py)
- [/home/holetown/resource_aware_exploration/scripts/drone_up.py](file:///home/holetown/resource_aware_exploration/scripts/drone_up.py)
- [/home/holetown/resource_aware_exploration/scripts/field/tests/test_drone_lane.py](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_drone_lane.py)
- [/home/holetown/resource_aware_exploration/scripts/husky_turn.py](file:///home/holetown/resource_aware_exploration/scripts/husky_turn.py)
- [/home/holetown/resource_aware_exploration/scripts/run_route_session.py](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py)
- [/home/holetown/resource_aware_exploration/scripts/sim_status.py](file:///home/holetown/resource_aware_exploration/scripts/sim_status.py)
- [/home/holetown/resource_aware_exploration/scripts/test_husky_physics.py](file:///home/holetown/resource_aware_exploration/scripts/test_husky_physics.py)
- [/home/holetown/resource_aware_exploration/scripts/tt_capture_run.py](file:///home/holetown/resource_aware_exploration/scripts/tt_capture_run.py)
- [/home/holetown/resource_aware_exploration/scripts/ue54_parity_probe.py](file:///home/holetown/resource_aware_exploration/scripts/ue54_parity_probe.py)
- [/home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_create_validation_map.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_create_validation_map.py)

## Audit Trail

- EXTRACTED: 255 (71%)
- INFERRED: 104 (29%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

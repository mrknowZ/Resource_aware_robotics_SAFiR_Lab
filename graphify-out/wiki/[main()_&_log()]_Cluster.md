# [main() & log()] Cluster

> 92 nodes · cohesion 0.04

## Key Concepts

- [main()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L455) (17 connections)
- [log()](file:///home/holetown/resource_aware_exploration/simulation/hercules/forest/build_forest_map.py#L27) (16 connections)
- [Rig](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L137) (16 connections)
- [PathFollower](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L13) (15 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/tt_capture_run.py#L61) (12 connections)
- [.husky()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L144) (11 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/ue54_parity_probe.py#L55) (10 connections)
- [.place()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L240) (9 connections)
- [.rescue()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L164) (9 connections)
- [build_forest_map.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/forest/build_forest_map.py#L1) (8 connections)
- [unreal_create_validation_map.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_create_validation_map.py#L1) (8 connections)
- [.ensure_airborne()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L178) (8 connections)
- [build_forest()](file:///home/holetown/resource_aware_exploration/simulation/hercules/forest/build_forest_map.py#L90) (7 connections)
- [build_week10_from_week08.py](file:///home/holetown/resource_aware_exploration/docs/reports/presentations/build_week10_from_week08.py#L1) (7 connections)
- [run_route_session.py](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L1) (7 connections)
- [Planner](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L72) (7 connections)
- [.plan()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L98) (7 connections)
- [require()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_create_validation_map.py#L31) (7 connections)
- [main()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_validate_j100.py#L58) (7 connections)
- [require()](file:///home/holetown/resource_aware_exploration/simulation/hercules/forest/build_forest_map.py#L31) (6 connections)
- [test_path_follow.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py#L1) (6 connections)
- [unreal_validate_j100.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_validate_j100.py#L1) (6 connections)
- [.initial_heading()](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L51) (6 connections)
- [check_run()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L394) (6 connections)
- [.drive_to()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L333) (6 connections)
- *... and 67 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class PathFollower {
        +path_follow.py()
        +.__init__()
        +._project()
        +.point_at()
        +.initial_heading()
        +.update()
    }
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

- [/home/holetown/resource_aware_exploration/docs/reports/presentations/build_week10_from_week08.py](file:///home/holetown/resource_aware_exploration/docs/reports/presentations/build_week10_from_week08.py)
- [/home/holetown/resource_aware_exploration/scripts/drive_straight_capture.py](file:///home/holetown/resource_aware_exploration/scripts/drive_straight_capture.py)
- [/home/holetown/resource_aware_exploration/scripts/drone_up.py](file:///home/holetown/resource_aware_exploration/scripts/drone_up.py)
- [/home/holetown/resource_aware_exploration/scripts/husky_turn.py](file:///home/holetown/resource_aware_exploration/scripts/husky_turn.py)
- [/home/holetown/resource_aware_exploration/scripts/path_follow.py](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py)
- [/home/holetown/resource_aware_exploration/scripts/run_route_session.py](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py)
- [/home/holetown/resource_aware_exploration/scripts/tt_capture_run.py](file:///home/holetown/resource_aware_exploration/scripts/tt_capture_run.py)
- [/home/holetown/resource_aware_exploration/scripts/ue54_parity_probe.py](file:///home/holetown/resource_aware_exploration/scripts/ue54_parity_probe.py)
- [/home/holetown/resource_aware_exploration/simulation/hercules/forest/build_forest_map.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/forest/build_forest_map.py)
- [/home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_create_validation_map.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_create_validation_map.py)
- [/home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_validate_j100.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_validate_j100.py)

## Audit Trail

- EXTRACTED: 304 (74%)
- INFERRED: 105 (26%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

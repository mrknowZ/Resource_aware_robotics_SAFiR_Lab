# [main() & main()] Cluster

> 148 nodes · cohesion 0.03

## Key Concepts

- [.update()](file:///home/holetown/resource_aware_exploration/ml/exploration/online.py#L33) (79 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/explore_live.py#L308) (34 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/drive_straight_capture.py#L139) (24 connections)
- [PathFollower](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L13) (21 connections)
- [OnlineModel](file:///home/holetown/resource_aware_exploration/ml/exploration/online.py#L20) (20 connections)
- [dijkstra()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L194) (19 connections)
- [.publish()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py#L88) (19 connections)
- [Viz](file:///home/holetown/resource_aware_exploration/scripts/explore_live.py#L76) (16 connections)
- [World](file:///home/holetown/resource_aware_exploration/ml/exploration/world.py#L18) (13 connections)
- [SurveyImagery](file:///home/holetown/resource_aware_exploration/ml/exploration/input_sheet.py#L34) (12 connections)
- [decide()](file:///home/holetown/resource_aware_exploration/ml/exploration/explorer.py#L23) (11 connections)
- [run_mission()](file:///home/holetown/resource_aware_exploration/ml/exploration/explorer.py#L73) (11 connections)
- [explore_live.py](file:///home/holetown/resource_aware_exploration/scripts/explore_live.py#L1) (11 connections)
- [gimbal_relative()](file:///home/holetown/resource_aware_exploration/scripts/gimbal.py#L60) (10 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/label_sheet.py#L32) (10 connections)
- [drive_leg()](file:///home/holetown/resource_aware_exploration/scripts/explore_live.py#L193) (9 connections)
- [qmul()](file:///home/holetown/resource_aware_exploration/scripts/gimbal.py#L22) (9 connections)
- [gimbal.py](file:///home/holetown/resource_aware_exploration/scripts/gimbal.py#L1) (9 connections)
- [render()](file:///home/holetown/resource_aware_exploration/ml/exploration/input_sheet.py#L111) (9 connections)
- [path_outcomes()](file:///home/holetown/resource_aware_exploration/ml/exploration/planner.py#L49) (9 connections)
- [measure_leg()](file:///home/holetown/resource_aware_exploration/scripts/explore_live.py#L222) (8 connections)
- [.candidates()](file:///home/holetown/resource_aware_exploration/scripts/explore_live.py#L134) (8 connections)
- [.factors()](file:///home/holetown/resource_aware_exploration/ml/exploration/online.py#L43) (8 connections)
- [test_correct_applies_factors_and_keeps_the_base()](file:///home/holetown/resource_aware_exploration/ml/exploration/tests/test_online.py#L38) (8 connections)
- [.to_ne()](file:///home/holetown/resource_aware_exploration/ml/exploration/world.py#L44) (8 connections)
- *... and 123 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Viz {
        +explore_live.py()
        +.__init__()
        +.P()
        +.base()
        +.cells()
        +.world_map()
        +.known()
        +.robot()
        +.candidates()
        +.sheet()
    }
    class SurveyImagery {
        +input_sheet.py()
        +.__init__()
        +.locate()
        +.patch()
        +.route_view()
    }
    class OnlineModel {
        +online.py()
        +.__init__()
        +._vec()
        +.update()
        +.factors()
        +.mz()
        +.correct()
        +.summary()
        +.save()
    }
    class PathFollower {
        +path_follow.py()
        +.__init__()
        +._project()
        +.point_at()
        +.initial_heading()
        +.update()
    }
    class World {
        +world.py()
        +.__post_init__()
        +.to_cell()
        +.to_ne()
        +.surface()
        +.visible_from()
    }
    Viz --> SurveyImagery
    Viz --> OnlineModel
    Viz --> World
    Viz --> PathFollower
    SurveyImagery --> Viz
    OnlineModel --> Viz
    PathFollower --> Viz
    World --> Viz
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/ml/costmap/costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/explorer.py](file:///home/holetown/resource_aware_exploration/ml/exploration/explorer.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/frontier.py](file:///home/holetown/resource_aware_exploration/ml/exploration/frontier.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/input_sheet.py](file:///home/holetown/resource_aware_exploration/ml/exploration/input_sheet.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/online.py](file:///home/holetown/resource_aware_exploration/ml/exploration/online.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/planner.py](file:///home/holetown/resource_aware_exploration/ml/exploration/planner.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/tests/test_exploration.py](file:///home/holetown/resource_aware_exploration/ml/exploration/tests/test_exploration.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/tests/test_online.py](file:///home/holetown/resource_aware_exploration/ml/exploration/tests/test_online.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/world.py](file:///home/holetown/resource_aware_exploration/ml/exploration/world.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py)
- [/home/holetown/resource_aware_exploration/scripts/drive_straight_capture.py](file:///home/holetown/resource_aware_exploration/scripts/drive_straight_capture.py)
- [/home/holetown/resource_aware_exploration/scripts/explore_live.py](file:///home/holetown/resource_aware_exploration/scripts/explore_live.py)
- [/home/holetown/resource_aware_exploration/scripts/field/label_sheet.py](file:///home/holetown/resource_aware_exploration/scripts/field/label_sheet.py)
- [/home/holetown/resource_aware_exploration/scripts/gimbal.py](file:///home/holetown/resource_aware_exploration/scripts/gimbal.py)
- [/home/holetown/resource_aware_exploration/scripts/path_follow.py](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_merge_datasets.py](file:///home/holetown/resource_aware_exploration/scripts/pc_merge_datasets.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_gimbal.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_gimbal.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py)

## Audit Trail

- EXTRACTED: 414 (51%)
- INFERRED: 393 (49%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

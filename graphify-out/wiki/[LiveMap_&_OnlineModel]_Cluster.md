# [LiveMap & OnlineModel] Cluster

> 119 nodes · cohesion 0.03

## Key Concepts

- [LiveMap](file:///home/holetown/resource_aware_exploration/ml/exploration/live_map.py#L32) (24 connections)
- [.publish()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py#L88) (23 connections)
- [OnlineModel](file:///home/holetown/resource_aware_exploration/ml/exploration/online.py#L20) (22 connections)
- [Viz](file:///home/holetown/resource_aware_exploration/scripts/explore_live.py#L83) (20 connections)
- [dijkstra()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L194) (19 connections)
- [World](file:///home/holetown/resource_aware_exploration/ml/exploration/world.py#L18) (15 connections)
- [SurveyImagery](file:///home/holetown/resource_aware_exploration/ml/exploration/input_sheet.py#L34) (14 connections)
- [decide()](file:///home/holetown/resource_aware_exploration/ml/exploration/explorer.py#L23) (11 connections)
- [run_mission()](file:///home/holetown/resource_aware_exploration/ml/exploration/explorer.py#L73) (11 connections)
- [render()](file:///home/holetown/resource_aware_exploration/ml/exploration/input_sheet.py#L111) (10 connections)
- [.integrate()](file:///home/holetown/resource_aware_exploration/ml/exploration/live_map.py#L77) (10 connections)
- [.cells()](file:///home/holetown/resource_aware_exploration/scripts/explore_live.py#L106) (9 connections)
- [path_outcomes()](file:///home/holetown/resource_aware_exploration/ml/exploration/planner.py#L49) (9 connections)
- [.to_ne()](file:///home/holetown/resource_aware_exploration/ml/exploration/world.py#L44) (9 connections)
- [.candidates()](file:///home/holetown/resource_aware_exploration/scripts/explore_live.py#L175) (8 connections)
- [.obstacles()](file:///home/holetown/resource_aware_exploration/scripts/explore_live.py#L136) (8 connections)
- [test_live_map.py](file:///home/holetown/resource_aware_exploration/ml/exploration/tests/test_live_map.py#L1) (8 connections)
- [.factors()](file:///home/holetown/resource_aware_exploration/ml/exploration/online.py#L43) (8 connections)
- [test_correct_applies_factors_and_keeps_the_base()](file:///home/holetown/resource_aware_exploration/ml/exploration/tests/test_online.py#L38) (8 connections)
- [rgba()](file:///home/holetown/resource_aware_exploration/scripts/explore_live.py#L71) (7 connections)
- [test_exploration.py](file:///home/holetown/resource_aware_exploration/ml/exploration/tests/test_exploration.py#L1) (7 connections)
- [.correct()](file:///home/holetown/resource_aware_exploration/ml/exploration/online.py#L58) (7 connections)
- [make_world()](file:///home/holetown/resource_aware_exploration/ml/exploration/tests/test_exploration.py#L11) (7 connections)
- [flat_scan()](file:///home/holetown/resource_aware_exploration/ml/exploration/tests/test_live_map.py#L12) (7 connections)
- [.visible_from()](file:///home/holetown/resource_aware_exploration/ml/exploration/world.py#L50) (7 connections)
- *... and 94 more nodes in this community*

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
        +.slope_map()
        +.obstacles()
        +.live_map()
        +.known()
    }
    class SurveyImagery {
        +input_sheet.py()
        +.__init__()
        +.locate()
        +.patch()
        +.route_view()
    }
    class LiveMap {
        +live_map.py()
        +.__init__()
        +.integrate_capture()
        +.occupancy_grid_nwu()
        +._cells()
        +.integrate()
        +.occupancy()
        +.elevation()
        +.area_m2()
        +.cell_keys()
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
    Viz --> LiveMap
    SurveyImagery --> Viz
    LiveMap --> Viz
    OnlineModel --> Viz
    World --> Viz
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/ml/costmap/costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/explorer.py](file:///home/holetown/resource_aware_exploration/ml/exploration/explorer.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/frontier.py](file:///home/holetown/resource_aware_exploration/ml/exploration/frontier.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/input_sheet.py](file:///home/holetown/resource_aware_exploration/ml/exploration/input_sheet.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/live_map.py](file:///home/holetown/resource_aware_exploration/ml/exploration/live_map.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/online.py](file:///home/holetown/resource_aware_exploration/ml/exploration/online.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/planner.py](file:///home/holetown/resource_aware_exploration/ml/exploration/planner.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/tests/test_exploration.py](file:///home/holetown/resource_aware_exploration/ml/exploration/tests/test_exploration.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/tests/test_live_map.py](file:///home/holetown/resource_aware_exploration/ml/exploration/tests/test_live_map.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/tests/test_online.py](file:///home/holetown/resource_aware_exploration/ml/exploration/tests/test_online.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/world.py](file:///home/holetown/resource_aware_exploration/ml/exploration/world.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py)
- [/home/holetown/resource_aware_exploration/scripts/explore_live.py](file:///home/holetown/resource_aware_exploration/scripts/explore_live.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_trajectory_outcomes.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_trajectory_outcomes.py)

## Audit Trail

- EXTRACTED: 325 (55%)
- INFERRED: 268 (45%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

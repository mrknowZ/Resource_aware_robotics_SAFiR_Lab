# [main() & LiveMap] Cluster

> 204 nodes · cohesion 0.02

## Key Concepts

- [main()](file:///home/holetown/resource_aware_exploration/scripts/explore_live.py#L380) (46 connections)
- [.run()](file:///home/holetown/resource_aware_exploration/ml/energy/battery.py#L144) (43 connections)
- [.publish()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py#L88) (28 connections)
- [LiveMap](file:///home/holetown/resource_aware_exploration/ml/exploration/live_map.py#L32) (24 connections)
- [PathFollower](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L13) (23 connections)
- [OnlineModel](file:///home/holetown/resource_aware_exploration/ml/exploration/online.py#L20) (22 connections)
- [Viz](file:///home/holetown/resource_aware_exploration/scripts/explore_live.py#L83) (20 connections)
- [World](file:///home/holetown/resource_aware_exploration/ml/exploration/world.py#L18) (15 connections)
- [SurveyImagery](file:///home/holetown/resource_aware_exploration/ml/exploration/input_sheet.py#L34) (14 connections)
- [Viewer](file:///home/holetown/resource_aware_exploration/scripts/predictor_input_rviz.py#L104) (14 connections)
- [explore_live.py](file:///home/holetown/resource_aware_exploration/scripts/explore_live.py#L1) (12 connections)
- [.spin()](file:///home/holetown/resource_aware_exploration/scripts/explore_live.py#L229) (11 connections)
- [decide()](file:///home/holetown/resource_aware_exploration/ml/exploration/explorer.py#L23) (11 connections)
- [run_mission()](file:///home/holetown/resource_aware_exploration/ml/exploration/explorer.py#L73) (11 connections)
- [.show()](file:///home/holetown/resource_aware_exploration/scripts/predictor_input_rviz.py#L197) (11 connections)
- [drive_leg()](file:///home/holetown/resource_aware_exploration/scripts/explore_live.py#L265) (10 connections)
- [test_scientific_boundaries.py](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_scientific_boundaries.py#L1) (10 connections)
- [render()](file:///home/holetown/resource_aware_exploration/ml/exploration/input_sheet.py#L111) (10 connections)
- [.integrate()](file:///home/holetown/resource_aware_exploration/ml/exploration/live_map.py#L77) (10 connections)
- [measure_leg()](file:///home/holetown/resource_aware_exploration/scripts/explore_live.py#L294) (9 connections)
- [.candidates()](file:///home/holetown/resource_aware_exploration/scripts/explore_live.py#L175) (9 connections)
- [.cells()](file:///home/holetown/resource_aware_exploration/scripts/explore_live.py#L106) (9 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/lane_drive_operator.py#L38) (9 connections)
- [path_outcomes()](file:///home/holetown/resource_aware_exploration/ml/exploration/planner.py#L49) (9 connections)
- [.marker()](file:///home/holetown/resource_aware_exploration/scripts/predictor_input_rviz.py#L172) (9 connections)
- *... and 179 more nodes in this community*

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
    class HerculesTwistToCarCmd {
        +hercules_twist_to_car_cmd.py()
        +.__init__()
        +.cmd_vel_callback()
        +.timer_callback()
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
    class PathFollower {
        +path_follow.py()
        +.__init__()
        +._project()
        +.point_at()
        +.initial_heading()
        +.update()
    }
    class Viewer {
        +predictor_input_rviz.py()
        +.__init__()
        +.z()
        +.P()
        +.hdr()
        +.publish_terrain()
        +.marker()
        +.publish_lanes()
        +.corner()
        +.show()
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
    Viz --> PathFollower
    SurveyImagery --> Viz
    LiveMap --> Viz
    OnlineModel --> Viz
    PathFollower --> Viz
    World --> Viz
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/front_bev.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/front_bev.py)
- [/home/holetown/resource_aware_exploration/ml/energy/battery.py](file:///home/holetown/resource_aware_exploration/ml/energy/battery.py)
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
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_twist_to_car_cmd.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_twist_to_car_cmd.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py)
- [/home/holetown/resource_aware_exploration/scripts/build_front_dataset.py](file:///home/holetown/resource_aware_exploration/scripts/build_front_dataset.py)
- [/home/holetown/resource_aware_exploration/scripts/explore_live.py](file:///home/holetown/resource_aware_exploration/scripts/explore_live.py)
- [/home/holetown/resource_aware_exploration/scripts/field/lane_drive_operator.py](file:///home/holetown/resource_aware_exploration/scripts/field/lane_drive_operator.py)
- [/home/holetown/resource_aware_exploration/scripts/field/tests/test_scientific_boundaries.py](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_scientific_boundaries.py)
- [/home/holetown/resource_aware_exploration/scripts/path_follow.py](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py)

## Audit Trail

- EXTRACTED: 590 (57%)
- INFERRED: 451 (43%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

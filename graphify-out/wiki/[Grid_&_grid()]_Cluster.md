# [Grid & grid()] Cluster

> 203 nodes · cohesion 0.02

## Key Concepts

- [Grid](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L139) (44 connections)
- [grid()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_visualization.py#L6) (24 connections)
- [run()](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L191) (22 connections)
- [test_multiobjective.py](file:///home/holetown/resource_aware_exploration/ml/costmap/test_multiobjective.py#L1) (19 connections)
- [geometry.py](file:///home/holetown/resource_aware_exploration/ml/trajectory/geometry.py#L1) (19 connections)
- [test_costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py#L1) (17 connections)
- [Weights](file:///home/holetown/resource_aware_exploration/ml/costmap/multiobjective.py#L43) (17 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/plan_drive_paths.py#L53) (17 connections)
- [cmd_sweep()](file:///home/holetown/resource_aware_exploration/scripts/plan_multiobjective.py#L193) (17 connections)
- [costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L1) (16 connections)
- [multiobjective.py](file:///home/holetown/resource_aware_exploration/ml/costmap/multiobjective.py#L1) (16 connections)
- [build_layers()](file:///home/holetown/resource_aware_exploration/scripts/plan_multiobjective.py#L54) (16 connections)
- [Safety](file:///home/holetown/resource_aware_exploration/ml/costmap/multiobjective.py#L58) (15 connections)
- [path_geometry()](file:///home/holetown/resource_aware_exploration/ml/trajectory/geometry.py#L373) (14 connections)
- [depth_heights()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L65) (13 connections)
- [CostLayers](file:///home/holetown/resource_aware_exploration/ml/costmap/multiobjective.py#L72) (13 connections)
- [cmd_reproduce()](file:///home/holetown/resource_aware_exploration/scripts/plan_multiobjective.py#L151) (13 connections)
- [cmd_validate()](file:///home/holetown/resource_aware_exploration/scripts/geometric_predictors.py#L153) (12 connections)
- [survey_height_map()](file:///home/holetown/resource_aware_exploration/ml/trajectory/geometry.py#L128) (12 connections)
- [geometric_predictors.py](file:///home/holetown/resource_aware_exploration/scripts/geometric_predictors.py#L1) (12 connections)
- [plan()](file:///home/holetown/resource_aware_exploration/ml/costmap/multiobjective.py#L225) (12 connections)
- [score_path()](file:///home/holetown/resource_aware_exploration/ml/costmap/multiobjective.py#L266) (12 connections)
- [cmd_plans()](file:///home/holetown/resource_aware_exploration/scripts/geometric_predictors.py#L86) (11 connections)
- [plan_multiobjective.py](file:///home/holetown/resource_aware_exploration/scripts/plan_multiobjective.py#L1) (11 connections)
- [dijkstra()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L192) (9 connections)
- *... and 178 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Grid {
        +costmap.py()
        +.__init__()
        +.centres()
        +.cell_of()
        +.xy_of()
        +.extent()
    }
    class HeightMap {
        +geometry.py()
        +.__post_init__()
        +.index()
        +.sample()
        +.obstacle_xy()
    }
    class LidarModel {
        +geometry.py()
        +.elevations_rad()
        +.directions_frd()
    }
    class CallableGeometry {
        +multiobjective.py()
        +.__init__()
        +.predict()
    }
    class CostLayers {
        +multiobjective.py()
        +.__post_init__()
        +.time_per_m()
    }
    class DiscFootprintStandIn {
        +multiobjective.py()
        +.__init__()
        +.predict()
    }
    class Safety {
        +multiobjective.py()
        +.as_dict()
    }
    class Weights {
        +multiobjective.py()
        +.as_dict()
    }
    class RaycastGeometry {
        +plan_multiobjective.py()
        +.__init__()
        +.predict()
    }
    Grid --> RaycastGeometry
    Grid --> LidarModel
    Grid --> HeightMap
    HeightMap --> Grid
    LidarModel --> Grid
    RaycastGeometry --> Grid
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/ml/costmap/costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py)
- [/home/holetown/resource_aware_exploration/ml/costmap/multiobjective.py](file:///home/holetown/resource_aware_exploration/ml/costmap/multiobjective.py)
- [/home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py)
- [/home/holetown/resource_aware_exploration/ml/costmap/test_multiobjective.py](file:///home/holetown/resource_aware_exploration/ml/costmap/test_multiobjective.py)
- [/home/holetown/resource_aware_exploration/ml/trajectory/geometry.py](file:///home/holetown/resource_aware_exploration/ml/trajectory/geometry.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/visualization.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/visualization.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_visualization.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_visualization.py)
- [/home/holetown/resource_aware_exploration/scripts/build_costmap.py](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py)
- [/home/holetown/resource_aware_exploration/scripts/geometric_predictors.py](file:///home/holetown/resource_aware_exploration/scripts/geometric_predictors.py)
- [/home/holetown/resource_aware_exploration/scripts/plan_drive_paths.py](file:///home/holetown/resource_aware_exploration/scripts/plan_drive_paths.py)
- [/home/holetown/resource_aware_exploration/scripts/plan_multiobjective.py](file:///home/holetown/resource_aware_exploration/scripts/plan_multiobjective.py)

## Audit Trail

- EXTRACTED: 550 (55%)
- INFERRED: 457 (45%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

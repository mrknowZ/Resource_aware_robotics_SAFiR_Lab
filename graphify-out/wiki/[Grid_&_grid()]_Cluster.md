# [Grid & grid()] Cluster

> 165 nodes · cohesion 0.03

## Key Concepts

- [Grid](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L141) (46 connections)
- [grid()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_visualization.py#L6) (28 connections)
- [run()](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L191) (22 connections)
- [geometry.py](file:///home/holetown/resource_aware_exploration/ml/trajectory/geometry.py#L1) (19 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/plan_drive_paths.py#L55) (19 connections)
- [test_costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py#L1) (17 connections)
- [cmd_sweep()](file:///home/holetown/resource_aware_exploration/scripts/plan_multiobjective.py#L201) (17 connections)
- [costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L1) (16 connections)
- [build_layers()](file:///home/holetown/resource_aware_exploration/scripts/plan_multiobjective.py#L62) (16 connections)
- [path_geometry()](file:///home/holetown/resource_aware_exploration/ml/trajectory/geometry.py#L373) (14 connections)
- [depth_heights()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L67) (13 connections)
- [.index()](file:///home/holetown/resource_aware_exploration/ml/trajectory/geometry.py#L82) (13 connections)
- [geometric_predictors.py](file:///home/holetown/resource_aware_exploration/scripts/geometric_predictors.py#L1) (13 connections)
- [cmd_reproduce()](file:///home/holetown/resource_aware_exploration/scripts/plan_multiobjective.py#L159) (13 connections)
- [cmd_validate()](file:///home/holetown/resource_aware_exploration/scripts/geometric_predictors.py#L161) (12 connections)
- [survey_height_map()](file:///home/holetown/resource_aware_exploration/ml/trajectory/geometry.py#L128) (12 connections)
- [plan_multiobjective.py](file:///home/holetown/resource_aware_exploration/scripts/plan_multiobjective.py#L1) (12 connections)
- [cmd_plans()](file:///home/holetown/resource_aware_exploration/scripts/geometric_predictors.py#L94) (11 connections)
- [surface_mesh()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/visualization.py#L15) (11 connections)
- [.cell_of()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L160) (10 connections)
- [path_profile()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L244) (10 connections)
- [HeightMap](file:///home/holetown/resource_aware_exploration/ml/trajectory/geometry.py#L65) (10 connections)
- [load_frames()](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L51) (8 connections)
- [test_obstacle_rules_tall_sharp_and_slope()](file:///home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py#L126) (8 connections)
- [.centres()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L155) (7 connections)
- *... and 140 more nodes in this community*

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
    class RaycastGeometry {
        +plan_multiobjective.py()
        +.__init__()
        +.predict()
    }
    class _Grid {
        +test_build_costmap_surface_map.py()
        +.__init__()
        +.centres()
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
- [/home/holetown/resource_aware_exploration/ml/costmap/feasibility.py](file:///home/holetown/resource_aware_exploration/ml/costmap/feasibility.py)
- [/home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py)
- [/home/holetown/resource_aware_exploration/ml/costmap/test_feasibility.py](file:///home/holetown/resource_aware_exploration/ml/costmap/test_feasibility.py)
- [/home/holetown/resource_aware_exploration/ml/trajectory/geometry.py](file:///home/holetown/resource_aware_exploration/ml/trajectory/geometry.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/visualization.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/visualization.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_visualization.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_visualization.py)
- [/home/holetown/resource_aware_exploration/scripts/build_costmap.py](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py)
- [/home/holetown/resource_aware_exploration/scripts/field/session_readings.py](file:///home/holetown/resource_aware_exploration/scripts/field/session_readings.py)
- [/home/holetown/resource_aware_exploration/scripts/geometric_predictors.py](file:///home/holetown/resource_aware_exploration/scripts/geometric_predictors.py)
- [/home/holetown/resource_aware_exploration/scripts/plan_drive_paths.py](file:///home/holetown/resource_aware_exploration/scripts/plan_drive_paths.py)
- [/home/holetown/resource_aware_exploration/scripts/plan_multiobjective.py](file:///home/holetown/resource_aware_exploration/scripts/plan_multiobjective.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_build_costmap_surface_map.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_build_costmap_surface_map.py)

## Audit Trail

- EXTRACTED: 469 (57%)
- INFERRED: 359 (43%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

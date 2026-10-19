# [Grid & close()] Cluster

> 102 nodes · cohesion 0.04

## Key Concepts

- [Grid](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L141) (46 connections)
- [close()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_validate_j100.py#L38) (28 connections)
- [grid()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_visualization.py#L6) (26 connections)
- [geometry.py](file:///home/holetown/resource_aware_exploration/ml/trajectory/geometry.py#L1) (19 connections)
- [path_geometry()](file:///home/holetown/resource_aware_exploration/ml/trajectory/geometry.py#L373) (14 connections)
- [.index()](file:///home/holetown/resource_aware_exploration/ml/trajectory/geometry.py#L82) (13 connections)
- [geometric_predictors.py](file:///home/holetown/resource_aware_exploration/scripts/geometric_predictors.py#L1) (13 connections)
- [cmd_validate()](file:///home/holetown/resource_aware_exploration/scripts/geometric_predictors.py#L161) (12 connections)
- [survey_height_map()](file:///home/holetown/resource_aware_exploration/ml/trajectory/geometry.py#L128) (12 connections)
- [cmd_plans()](file:///home/holetown/resource_aware_exploration/scripts/geometric_predictors.py#L94) (11 connections)
- [HeightMap](file:///home/holetown/resource_aware_exploration/ml/trajectory/geometry.py#L65) (10 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/label_sheet.py#L32) (10 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/s3_result_figures.py#L114) (10 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/colour_ridge_baseline.py#L75) (8 connections)
- [build_map()](file:///home/holetown/resource_aware_exploration/scripts/geometric_predictors.py#L76) (7 connections)
- [s3_result_figures.py](file:///home/holetown/resource_aware_exploration/scripts/field/s3_result_figures.py#L1) (7 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/plot_round_results.py#L148) (7 connections)
- [main()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_validate_j100.py#L58) (7 connections)
- [plot_plans()](file:///home/holetown/resource_aware_exploration/scripts/geometric_predictors.py#L126) (6 connections)
- [ground_attitude()](file:///home/holetown/resource_aware_exploration/ml/trajectory/geometry.py#L206) (6 connections)
- [.sample()](file:///home/holetown/resource_aware_exploration/ml/trajectory/geometry.py#L89) (6 connections)
- [plot_round_results.py](file:///home/holetown/resource_aware_exploration/scripts/plot_round_results.py#L1) (6 connections)
- [unreal_validate_j100.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_validate_j100.py#L1) (6 connections)
- [RaycastGeometry](file:///home/holetown/resource_aware_exploration/scripts/plan_multiobjective.py#L111) (6 connections)
- [fig2()](file:///home/holetown/resource_aware_exploration/scripts/plot_round_results.py#L86) (6 connections)
- *... and 77 more nodes in this community*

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
- [/home/holetown/resource_aware_exploration/ml/costmap/test_feasibility.py](file:///home/holetown/resource_aware_exploration/ml/costmap/test_feasibility.py)
- [/home/holetown/resource_aware_exploration/ml/trajectory/geometry.py](file:///home/holetown/resource_aware_exploration/ml/trajectory/geometry.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/visualization.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/visualization.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_visualization.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_visualization.py)
- [/home/holetown/resource_aware_exploration/scripts/colour_ridge_baseline.py](file:///home/holetown/resource_aware_exploration/scripts/colour_ridge_baseline.py)
- [/home/holetown/resource_aware_exploration/scripts/field/label_sheet.py](file:///home/holetown/resource_aware_exploration/scripts/field/label_sheet.py)
- [/home/holetown/resource_aware_exploration/scripts/field/s3_result_figures.py](file:///home/holetown/resource_aware_exploration/scripts/field/s3_result_figures.py)
- [/home/holetown/resource_aware_exploration/scripts/geometric_predictors.py](file:///home/holetown/resource_aware_exploration/scripts/geometric_predictors.py)
- [/home/holetown/resource_aware_exploration/scripts/plan_multiobjective.py](file:///home/holetown/resource_aware_exploration/scripts/plan_multiobjective.py)
- [/home/holetown/resource_aware_exploration/scripts/plot_round_results.py](file:///home/holetown/resource_aware_exploration/scripts/plot_round_results.py)
- [/home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_validate_j100.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_validate_j100.py)

## Audit Trail

- EXTRACTED: 302 (57%)
- INFERRED: 231 (43%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

# [Grid & path_geometry()] Cluster

> 78 nodes · cohesion 0.05

## Key Concepts

- [Grid](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L141) (46 connections)
- [geometry.py](file:///home/holetown/resource_aware_exploration/ml/trajectory/geometry.py#L1) (19 connections)
- [path_geometry()](file:///home/holetown/resource_aware_exploration/ml/trajectory/geometry.py#L373) (14 connections)
- [.index()](file:///home/holetown/resource_aware_exploration/ml/trajectory/geometry.py#L82) (13 connections)
- [geometric_predictors.py](file:///home/holetown/resource_aware_exploration/scripts/geometric_predictors.py#L1) (13 connections)
- [Predictor](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L64) (12 connections)
- [cmd_validate()](file:///home/holetown/resource_aware_exploration/scripts/geometric_predictors.py#L161) (12 connections)
- [survey_height_map()](file:///home/holetown/resource_aware_exploration/ml/trajectory/geometry.py#L128) (12 connections)
- [cmd_plans()](file:///home/holetown/resource_aware_exploration/scripts/geometric_predictors.py#L94) (11 connections)
- [HeightMap](file:///home/holetown/resource_aware_exploration/ml/trajectory/geometry.py#L65) (10 connections)
- [._init_paper()](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L93) (8 connections)
- [.__init__()](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L68) (7 connections)
- [build_map()](file:///home/holetown/resource_aware_exploration/scripts/geometric_predictors.py#L76) (7 connections)
- [plot_plans()](file:///home/holetown/resource_aware_exploration/scripts/geometric_predictors.py#L126) (6 connections)
- [ground_attitude()](file:///home/holetown/resource_aware_exploration/ml/trajectory/geometry.py#L206) (6 connections)
- [.sample()](file:///home/holetown/resource_aware_exploration/ml/trajectory/geometry.py#L89) (6 connections)
- [RaycastGeometry](file:///home/holetown/resource_aware_exploration/scripts/plan_multiobjective.py#L111) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/session_readings.py#L57) (6 connections)
- [.extent()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L170) (5 connections)
- [load_scans()](file:///home/holetown/resource_aware_exploration/scripts/geometric_predictors.py#L153) (5 connections)
- [cast_scan()](file:///home/holetown/resource_aware_exploration/ml/trajectory/geometry.py#L227) (5 connections)
- [known_area_cells()](file:///home/holetown/resource_aware_exploration/ml/trajectory/geometry.py#L298) (5 connections)
- [LidarModel](file:///home/holetown/resource_aware_exploration/ml/trajectory/geometry.py#L33) (5 connections)
- [.directions_frd()](file:///home/holetown/resource_aware_exploration/ml/trajectory/geometry.py#L49) (5 connections)
- [measured_drive_labels()](file:///home/holetown/resource_aware_exploration/ml/trajectory/geometry.py#L434) (5 connections)
- *... and 53 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Predictor {
        +build_costmap.py()
        +.__init__()
        +._init_paper()
        +._paper_batch()
        +.tensor()
        +.__call__()
    }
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
    Predictor --> Grid
    Grid --> RaycastGeometry
    Grid --> Predictor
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
- [/home/holetown/resource_aware_exploration/scripts/build_costmap.py](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py)
- [/home/holetown/resource_aware_exploration/scripts/field/session_readings.py](file:///home/holetown/resource_aware_exploration/scripts/field/session_readings.py)
- [/home/holetown/resource_aware_exploration/scripts/geometric_predictors.py](file:///home/holetown/resource_aware_exploration/scripts/geometric_predictors.py)
- [/home/holetown/resource_aware_exploration/scripts/plan_multiobjective.py](file:///home/holetown/resource_aware_exploration/scripts/plan_multiobjective.py)

## Audit Trail

- EXTRACTED: 235 (61%)
- INFERRED: 151 (39%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

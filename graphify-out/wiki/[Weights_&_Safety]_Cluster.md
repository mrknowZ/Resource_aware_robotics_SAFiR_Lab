# [Weights & Safety] Cluster

> 210 nodes · cohesion 0.02

## Key Concepts

- [Weights](file:///home/holetown/resource_aware_exploration/ml/costmap/multiobjective.py#L46) (30 connections)
- [Safety](file:///home/holetown/resource_aware_exploration/ml/costmap/multiobjective.py#L62) (28 connections)
- [test_multiobjective.py](file:///home/holetown/resource_aware_exploration/ml/costmap/test_multiobjective.py#L1) (26 connections)
- [score_path()](file:///home/holetown/resource_aware_exploration/ml/costmap/multiobjective.py#L316) (26 connections)
- [grid()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_visualization.py#L6) (26 connections)
- [run()](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L191) (22 connections)
- [test_feasibility.py](file:///home/holetown/resource_aware_exploration/ml/costmap/test_feasibility.py#L1) (20 connections)
- [multiobjective.py](file:///home/holetown/resource_aware_exploration/ml/costmap/multiobjective.py#L1) (19 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/plan_drive_paths.py#L55) (19 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/real_costmap_routes.py#L49) (19 connections)
- [plan()](file:///home/holetown/resource_aware_exploration/ml/costmap/multiobjective.py#L260) (18 connections)
- [test_costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py#L1) (17 connections)
- [cmd_sweep()](file:///home/holetown/resource_aware_exploration/scripts/plan_multiobjective.py#L201) (17 connections)
- [validate_path_feasibility()](file:///home/holetown/resource_aware_exploration/ml/costmap/feasibility.py#L65) (16 connections)
- [costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L1) (16 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/multiobjective_drone_routes.py#L101) (16 connections)
- [build_layers()](file:///home/holetown/resource_aware_exploration/scripts/plan_multiobjective.py#L62) (16 connections)
- [depth_heights()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L67) (13 connections)
- [cell_cost()](file:///home/holetown/resource_aware_exploration/ml/costmap/multiobjective.py#L170) (13 connections)
- [CostLayers](file:///home/holetown/resource_aware_exploration/ml/costmap/multiobjective.py#L79) (13 connections)
- [cmd_reproduce()](file:///home/holetown/resource_aware_exploration/scripts/plan_multiobjective.py#L159) (13 connections)
- [nadir_world_to_pixel()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py#L263) (12 connections)
- [plan_multiobjective.py](file:///home/holetown/resource_aware_exploration/scripts/plan_multiobjective.py#L1) (12 connections)
- [valid_fixture_layers()](file:///home/holetown/resource_aware_exploration/ml/costmap/test_multiobjective.py#L18) (11 connections)
- [.cell_of()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L160) (10 connections)
- *... and 185 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Feasibility {
        +feasibility.py()
        +.reject()
        +.as_dict()
    }
    class InfeasiblePath {
        +feasibility.py()
        +.__init__()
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
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py)
- [/home/holetown/resource_aware_exploration/ml/costmap/costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py)
- [/home/holetown/resource_aware_exploration/ml/costmap/feasibility.py](file:///home/holetown/resource_aware_exploration/ml/costmap/feasibility.py)
- [/home/holetown/resource_aware_exploration/ml/costmap/multiobjective.py](file:///home/holetown/resource_aware_exploration/ml/costmap/multiobjective.py)
- [/home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py)
- [/home/holetown/resource_aware_exploration/ml/costmap/test_feasibility.py](file:///home/holetown/resource_aware_exploration/ml/costmap/test_feasibility.py)
- [/home/holetown/resource_aware_exploration/ml/costmap/test_multiobjective.py](file:///home/holetown/resource_aware_exploration/ml/costmap/test_multiobjective.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/visualization.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/visualization.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_visualization.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_visualization.py)
- [/home/holetown/resource_aware_exploration/scripts/build_costmap.py](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py)
- [/home/holetown/resource_aware_exploration/scripts/field/build_lidar_patch_features.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_lidar_patch_features.py)
- [/home/holetown/resource_aware_exploration/scripts/field/multiobjective_drone_routes.py](file:///home/holetown/resource_aware_exploration/scripts/field/multiobjective_drone_routes.py)
- [/home/holetown/resource_aware_exploration/scripts/field/planner_eval_cross_day.py](file:///home/holetown/resource_aware_exploration/scripts/field/planner_eval_cross_day.py)
- [/home/holetown/resource_aware_exploration/scripts/field/real_costmap_routes.py](file:///home/holetown/resource_aware_exploration/scripts/field/real_costmap_routes.py)
- [/home/holetown/resource_aware_exploration/scripts/plan_drive_paths.py](file:///home/holetown/resource_aware_exploration/scripts/plan_drive_paths.py)
- [/home/holetown/resource_aware_exploration/scripts/plan_multiobjective.py](file:///home/holetown/resource_aware_exploration/scripts/plan_multiobjective.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_build_lidar_patch_features.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_build_lidar_patch_features.py)

## Audit Trail

- EXTRACTED: 560 (50%)
- INFERRED: 554 (50%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

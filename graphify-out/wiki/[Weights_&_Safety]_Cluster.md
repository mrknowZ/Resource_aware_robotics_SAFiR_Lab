# [Weights & Safety] Cluster

> 120 nodes · cohesion 0.04

## Key Concepts

- [Weights](file:///home/holetown/resource_aware_exploration/ml/costmap/multiobjective.py#L46) (30 connections)
- [Safety](file:///home/holetown/resource_aware_exploration/ml/costmap/multiobjective.py#L62) (28 connections)
- [test_multiobjective.py](file:///home/holetown/resource_aware_exploration/ml/costmap/test_multiobjective.py#L1) (26 connections)
- [score_path()](file:///home/holetown/resource_aware_exploration/ml/costmap/multiobjective.py#L316) (26 connections)
- [test_feasibility.py](file:///home/holetown/resource_aware_exploration/ml/costmap/test_feasibility.py#L1) (20 connections)
- [multiobjective.py](file:///home/holetown/resource_aware_exploration/ml/costmap/multiobjective.py#L1) (19 connections)
- [plan()](file:///home/holetown/resource_aware_exploration/ml/costmap/multiobjective.py#L260) (18 connections)
- [validate_path_feasibility()](file:///home/holetown/resource_aware_exploration/ml/costmap/feasibility.py#L65) (16 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/multiobjective_drone_routes.py#L101) (16 connections)
- [cell_cost()](file:///home/holetown/resource_aware_exploration/ml/costmap/multiobjective.py#L170) (13 connections)
- [CostLayers](file:///home/holetown/resource_aware_exploration/ml/costmap/multiobjective.py#L79) (13 connections)
- [valid_fixture_layers()](file:///home/holetown/resource_aware_exploration/ml/costmap/test_multiobjective.py#L18) (11 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/planner_eval_cross_day.py#L40) (10 connections)
- [fixture_layers()](file:///home/holetown/resource_aware_exploration/ml/costmap/test_multiobjective.py#L27) (10 connections)
- [feasibility.py](file:///home/holetown/resource_aware_exploration/ml/costmap/feasibility.py#L1) (9 connections)
- [candidate_paths()](file:///home/holetown/resource_aware_exploration/ml/costmap/multiobjective.py#L364) (9 connections)
- [geometry()](file:///home/holetown/resource_aware_exploration/scripts/field/build_lidar_patch_features.py#L40) (8 connections)
- [require_feasible()](file:///home/holetown/resource_aware_exploration/ml/costmap/feasibility.py#L43) (8 connections)
- [layers()](file:///home/holetown/resource_aware_exploration/ml/costmap/test_feasibility.py#L8) (8 connections)
- [test_clearance_penalty_pushes_path_away_from_obstacle()](file:///home/holetown/resource_aware_exploration/ml/costmap/test_multiobjective.py#L75) (8 connections)
- [inflate()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L127) (7 connections)
- [route_record()](file:///home/holetown/resource_aware_exploration/ml/costmap/feasibility.py#L166) (7 connections)
- [validate_sampled_line()](file:///home/holetown/resource_aware_exploration/ml/costmap/feasibility.py#L183) (7 connections)
- [choose()](file:///home/holetown/resource_aware_exploration/ml/costmap/multiobjective.py#L406) (7 connections)
- [clearance_map()](file:///home/holetown/resource_aware_exploration/ml/costmap/multiobjective.py#L132) (7 connections)
- *... and 95 more nodes in this community*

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

- [/home/holetown/resource_aware_exploration/ml/costmap/costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py)
- [/home/holetown/resource_aware_exploration/ml/costmap/feasibility.py](file:///home/holetown/resource_aware_exploration/ml/costmap/feasibility.py)
- [/home/holetown/resource_aware_exploration/ml/costmap/multiobjective.py](file:///home/holetown/resource_aware_exploration/ml/costmap/multiobjective.py)
- [/home/holetown/resource_aware_exploration/ml/costmap/test_feasibility.py](file:///home/holetown/resource_aware_exploration/ml/costmap/test_feasibility.py)
- [/home/holetown/resource_aware_exploration/ml/costmap/test_multiobjective.py](file:///home/holetown/resource_aware_exploration/ml/costmap/test_multiobjective.py)
- [/home/holetown/resource_aware_exploration/scripts/field/build_lidar_patch_features.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_lidar_patch_features.py)
- [/home/holetown/resource_aware_exploration/scripts/field/multiobjective_drone_routes.py](file:///home/holetown/resource_aware_exploration/scripts/field/multiobjective_drone_routes.py)
- [/home/holetown/resource_aware_exploration/scripts/field/planner_eval_cross_day.py](file:///home/holetown/resource_aware_exploration/scripts/field/planner_eval_cross_day.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_build_lidar_patch_features.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_build_lidar_patch_features.py)

## Audit Trail

- EXTRACTED: 329 (52%)
- INFERRED: 304 (48%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

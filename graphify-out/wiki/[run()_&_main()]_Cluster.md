# [run() & main()] Cluster

> 84 nodes · cohesion 0.04

## Key Concepts

- [run()](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L127) (38 connections)
- [test_costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py#L1) (17 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/plan_drive_paths.py#L48) (17 connections)
- [costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L1) (16 connections)
- [Grid](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L139) (13 connections)
- [depth_heights()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L65) (9 connections)
- [test_obstacle_rules_tall_sharp_and_slope()](file:///home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py#L126) (8 connections)
- [Predictor](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L61) (7 connections)
- [dijkstra()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L192) (7 connections)
- [path_profile()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L238) (7 connections)
- [load_frames()](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L48) (6 connections)
- [fuse_footprints()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L173) (6 connections)
- [.cell_of()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L158) (6 connections)
- [path_label_fractions()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L251) (6 connections)
- [costmap.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py#L1) (6 connections)
- [build_costmap.py](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L1) (6 connections)
- [_bump()](file:///home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py#L96) (6 connections)
- [_nadir_depth()](file:///home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py#L84) (6 connections)
- [.tensor()](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L87) (5 connections)
- [.centres()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L153) (5 connections)
- [.xy_of()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L165) (5 connections)
- [straight_path()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L227) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/capture_landscape_runs.py#L79) (4 connections)
- [combine_frames()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L117) (4 connections)
- [inflate()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L125) (4 connections)
- *... and 59 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Predictor {
        +build_costmap.py()
        +.__init__()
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
    Predictor --> Grid
    Grid --> Predictor
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/__init__.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/__init__.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/__init__.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/__init__.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py)
- [/home/holetown/resource_aware_exploration/ml/costmap/costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py)
- [/home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py)
- [/home/holetown/resource_aware_exploration/ml/terrain_costs/__init__.py](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/__init__.py)
- [/home/holetown/resource_aware_exploration/scripts/build_costmap.py](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py)
- [/home/holetown/resource_aware_exploration/scripts/capture_landscape_runs.py](file:///home/holetown/resource_aware_exploration/scripts/capture_landscape_runs.py)
- [/home/holetown/resource_aware_exploration/scripts/plan_drive_paths.py](file:///home/holetown/resource_aware_exploration/scripts/plan_drive_paths.py)

## Audit Trail

- EXTRACTED: 206 (59%)
- INFERRED: 143 (41%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

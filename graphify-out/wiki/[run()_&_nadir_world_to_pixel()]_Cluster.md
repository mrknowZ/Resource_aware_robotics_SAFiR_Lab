# [run() & nadir_world_to_pixel()] Cluster

> 84 nodes · cohesion 0.04

## Key Concepts

- [run()](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L127) (38 connections)
- [nadir_world_to_pixel()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py#L263) (11 connections)
- [costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L1) (11 connections)
- [sim_status.py](file:///home/holetown/resource_aware_exploration/scripts/sim_status.py#L1) (11 connections)
- [Grid](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L56) (10 connections)
- [test_costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py#L1) (10 connections)
- [Predictor](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L61) (7 connections)
- [load_frames()](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L48) (6 connections)
- [dijkstra()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L109) (6 connections)
- [fuse_footprints()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L90) (6 connections)
- [path_profile()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L155) (6 connections)
- [costmap.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py#L1) (6 connections)
- [build_costmap.py](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L1) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/sim_status.py#L316) (6 connections)
- [query_sim()](file:///home/holetown/resource_aware_exploration/scripts/sim_status.py#L143) (6 connections)
- [.tensor()](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L87) (5 connections)
- [path_label_fractions()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L168) (5 connections)
- [unreal_processes()](file:///home/holetown/resource_aware_exploration/scripts/sim_status.py#L60) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/capture_landscape_runs.py#L79) (4 connections)
- [.cell_of()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L75) (4 connections)
- [patch_inside()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L44) (4 connections)
- [straight_path()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L144) (4 connections)
- [__init__.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/__init__.py#L1) (4 connections)
- [visualize.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py#L1) (4 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/run_corridor_session.py#L43) (4 connections)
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
- [/home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py)
- [/home/holetown/resource_aware_exploration/ml/costmap/costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py)
- [/home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py)
- [/home/holetown/resource_aware_exploration/ml/terrain_costs/__init__.py](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/__init__.py)
- [/home/holetown/resource_aware_exploration/scripts/build_costmap.py](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py)
- [/home/holetown/resource_aware_exploration/scripts/capture_landscape_runs.py](file:///home/holetown/resource_aware_exploration/scripts/capture_landscape_runs.py)
- [/home/holetown/resource_aware_exploration/scripts/run_corridor_session.py](file:///home/holetown/resource_aware_exploration/scripts/run_corridor_session.py)
- [/home/holetown/resource_aware_exploration/scripts/sim_status.py](file:///home/holetown/resource_aware_exploration/scripts/sim_status.py)

## Audit Trail

- EXTRACTED: 201 (65%)
- INFERRED: 107 (35%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

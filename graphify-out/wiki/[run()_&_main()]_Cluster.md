# [run() & main()] Cluster

> 96 nodes · cohesion 0.04

## Key Concepts

- [run()](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L191) (43 connections)
- [test_costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py#L1) (17 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/plan_drive_paths.py#L53) (17 connections)
- [costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L1) (16 connections)
- [Grid](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L139) (15 connections)
- [nadir_world_to_pixel()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py#L263) (12 connections)
- [Predictor](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L64) (10 connections)
- [depth_heights()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L65) (10 connections)
- [test_obstacle_rules_tall_sharp_and_slope()](file:///home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py#L126) (8 connections)
- [.__init__()](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L68) (7 connections)
- [._init_paper()](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L93) (7 connections)
- [dijkstra()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L192) (7 connections)
- [path_profile()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L238) (7 connections)
- [build_costmap.py](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L1) (7 connections)
- [load_frames()](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L51) (6 connections)
- [surface_map()](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L150) (6 connections)
- [fuse_footprints()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L173) (6 connections)
- [.cell_of()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L158) (6 connections)
- [path_label_fractions()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L251) (6 connections)
- [make_spec()](file:///home/holetown/resource_aware_exploration/scripts/make_field_spec.py#L50) (6 connections)
- [_bump()](file:///home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py#L96) (6 connections)
- [_nadir_depth()](file:///home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py#L84) (6 connections)
- [.centres()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L153) (5 connections)
- [.xy_of()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L165) (5 connections)
- [straight_path()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L227) (5 connections)
- *... and 71 more nodes in this community*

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
    class _Grid {
        +test_build_costmap_surface_map.py()
        +.__init__()
        +.centres()
    }
    Predictor --> Grid
    Grid --> Predictor
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py)
- [/home/holetown/resource_aware_exploration/ml/costmap/costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py)
- [/home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py)
- [/home/holetown/resource_aware_exploration/scripts/build_costmap.py](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py)
- [/home/holetown/resource_aware_exploration/scripts/capture_landscape_runs.py](file:///home/holetown/resource_aware_exploration/scripts/capture_landscape_runs.py)
- [/home/holetown/resource_aware_exploration/scripts/make_field_spec.py](file:///home/holetown/resource_aware_exploration/scripts/make_field_spec.py)
- [/home/holetown/resource_aware_exploration/scripts/plan_drive_paths.py](file:///home/holetown/resource_aware_exploration/scripts/plan_drive_paths.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_build_costmap_surface_map.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_build_costmap_surface_map.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_make_field_spec.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_make_field_spec.py)

## Audit Trail

- EXTRACTED: 231 (55%)
- INFERRED: 188 (45%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

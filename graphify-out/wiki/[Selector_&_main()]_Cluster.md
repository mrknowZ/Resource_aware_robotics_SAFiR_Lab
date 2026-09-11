# [Selector & main()] Cluster

> 13 nodes · cohesion 0.33

## Key Concepts

- [Selector](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/live_goal_selector.py#L140) (8 connections)
- [live_goal_selector.py](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/live_goal_selector.py#L1) (7 connections)
- [live_goal_selector.py](file:///home/holetown/resource_aware_exploration/experiments/20260902T185229Z_j100_warehouse_p1b_r02/live_goal_selector.py#L1) (7 connections)
- [main()](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/live_goal_selector.py#L188) (7 connections)
- [value_at()](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/live_goal_selector.py#L58) (5 connections)
- [corridor_is_safe()](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/live_goal_selector.py#L66) (4 connections)
- [costmap_footprint_corridor_is_clear()](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/live_goal_selector.py#L102) (4 connections)
- [world_to_cell()](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/live_goal_selector.py#L42) (4 connections)
- [yaw_from_quaternion()](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/live_goal_selector.py#L35) (4 connections)
- [.__init__()](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/live_goal_selector.py#L141) (1 connections)
- [._on_global_costmap()](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/live_goal_selector.py#L175) (1 connections)
- [._on_local_costmap()](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/live_goal_selector.py#L180) (1 connections)
- [._on_map()](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/live_goal_selector.py#L170) (1 connections)

## Class Diagram

```mermaid
classDiagram
    class Selector {
        +live_goal_selector.py()
        +.__init__()
        +._on_map()
        +._on_global_costmap()
        +._on_local_costmap()
        +live_goal_selector.py()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/live_goal_selector.py](file:///home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/live_goal_selector.py)
- [/home/holetown/resource_aware_exploration/experiments/20260902T185229Z_j100_warehouse_p1b_r02/live_goal_selector.py](file:///home/holetown/resource_aware_exploration/experiments/20260902T185229Z_j100_warehouse_p1b_r02/live_goal_selector.py)

## Audit Trail

- EXTRACTED: 53 (98%)
- INFERRED: 1 (2%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
# [plan_astar() & run_mission()] Cluster

> 93 nodes · cohesion 0.03

## Key Concepts

- [plan_astar()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/planner.py#L74) (28 connections)
- [test_adversarial_planner.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_planner.py#L1) (19 connections)
- [test_planner.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_planner.py#L1) (13 connections)
- [run_mission()](file:///home/holetown/resource_aware_exploration/ml/exploration/explorer.py#L23) (11 connections)
- [World](file:///home/holetown/resource_aware_exploration/ml/exploration/world.py#L18) (8 connections)
- [planner.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/planner.py#L1) (7 connections)
- [test_exploration.py](file:///home/holetown/resource_aware_exploration/ml/exploration/tests/test_exploration.py#L1) (7 connections)
- [make_world()](file:///home/holetown/resource_aware_exploration/ml/exploration/tests/test_exploration.py#L11) (7 connections)
- [_is_contiguous_path()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_planner.py#L35) (7 connections)
- [planner.py](file:///home/holetown/resource_aware_exploration/ml/exploration/planner.py#L1) (5 connections)
- [dijkstra_oracle()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_planner.py#L59) (5 connections)
- [test_astar_optimality_across_randomized_costmaps()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_planner.py#L208) (5 connections)
- [.visible_from()](file:///home/holetown/resource_aware_exploration/ml/exploration/world.py#L50) (5 connections)
- [frontier_clusters()](file:///home/holetown/resource_aware_exploration/ml/exploration/frontier.py#L6) (4 connections)
- [explorer.py](file:///home/holetown/resource_aware_exploration/ml/exploration/explorer.py#L1) (4 connections)
- [octile_distance()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/planner.py#L19) (4 connections)
- [test_corner_cutting_diagonal_wall_quadrant_isolation()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_planner.py#L422) (4 connections)
- [test_octile_heuristic_admissibility_vs_true_shortest_distance()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_planner.py#L584) (4 connections)
- [test_dijkstra_avoids_water_and_steep_cells()](file:///home/holetown/resource_aware_exploration/ml/exploration/tests/test_exploration.py#L36) (4 connections)
- [test_frontier_is_the_edge_of_the_known_area()](file:///home/holetown/resource_aware_exploration/ml/exploration/tests/test_exploration.py#L29) (4 connections)
- [_create_synthetic_barrier_costmap()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_planner.py#L24) (4 connections)
- [test_astar_corner_cutting_prevention()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_planner.py#L153) (4 connections)
- [test_astar_dino_terrain_cost_chooses_lower_cost_than_uniform()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_planner.py#L87) (4 connections)
- [test_astar_uniform_cost_returns_valid_path()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_planner.py#L54) (4 connections)
- [frontier.py](file:///home/holetown/resource_aware_exploration/ml/exploration/frontier.py#L1) (3 connections)
- *... and 68 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class World {
        +world.py()
        +.__post_init__()
        +.to_cell()
        +.to_ne()
        +.surface()
        +.visible_from()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/planner.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/planner.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_planner.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_planner.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_planner.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_planner.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/explorer.py](file:///home/holetown/resource_aware_exploration/ml/exploration/explorer.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/frontier.py](file:///home/holetown/resource_aware_exploration/ml/exploration/frontier.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/planner.py](file:///home/holetown/resource_aware_exploration/ml/exploration/planner.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/tests/test_exploration.py](file:///home/holetown/resource_aware_exploration/ml/exploration/tests/test_exploration.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/world.py](file:///home/holetown/resource_aware_exploration/ml/exploration/world.py)

## Audit Trail

- EXTRACTED: 215 (72%)
- INFERRED: 85 (28%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

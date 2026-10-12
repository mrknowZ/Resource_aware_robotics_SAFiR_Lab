# [plan_astar() & audit_bag()] Cluster

> 104 nodes · cohesion 0.04

## Key Concepts

- [plan_astar()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/planner.py#L74) (28 connections)
- [.add()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L105) (23 connections)
- [test_adversarial_planner.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_planner.py#L1) (19 connections)
- [test_record_outdoor.py](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py#L1) (18 connections)
- [record_outdoor.py](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L1) (14 connections)
- [test_planner.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_planner.py#L1) (13 connections)
- [audit_bag()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L278) (12 connections)
- [config()](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py#L19) (11 connections)
- [Samples](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L94) (10 connections)
- [assess()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L185) (9 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L403) (9 connections)
- [record_process()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L335) (8 connections)
- [planner.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/planner.py#L1) (7 connections)
- [live_probe()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L243) (7 connections)
- [_is_contiguous_path()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_planner.py#L35) (7 connections)
- [load_config()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L46) (6 connections)
- [fixture_selection()](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py#L23) (6 connections)
- [test_argv_preserves_spaces_without_shell_eval()](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py#L93) (6 connections)
- [.report()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L165) (5 connections)
- [select_topics()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L68) (5 connections)
- [dijkstra_oracle()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_planner.py#L59) (5 connections)
- [test_astar_optimality_across_randomized_costmaps()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_planner.py#L208) (5 connections)
- [test_blocked_preflight_cannot_start_recorder()](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py#L161) (5 connections)
- [test_fifty_hz_capture_is_not_a_thirty_hz_label_pass()](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py#L63) (5 connections)
- [test_fixture_sqlite_is_decoded_offline_and_missing_streams_rejected()](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py#L123) (5 connections)
- *... and 79 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Samples {
        +record_outdoor.py()
        +.__init__()
        +.add()
        +.report()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/planner.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/planner.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_planner.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_planner.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_planner.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_planner.py)
- [/home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py)
- [/home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py)
- [/home/holetown/resource_aware_exploration/scripts/merge_datasets.py](file:///home/holetown/resource_aware_exploration/scripts/merge_datasets.py)

## Audit Trail

- EXTRACTED: 294 (69%)
- INFERRED: 131 (31%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

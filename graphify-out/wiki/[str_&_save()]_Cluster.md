# [str & save()] Cluster

> 96 nodes · cohesion 0.03

## Key Concepts

- **str** (84 connections)
- [save()](file:///home/holetown/resource_aware_exploration/scripts/plot_wp5_expanded.py#L49) (34 connections)
- [TestCLIErrorHandlingStress](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L539) (16 connections)
- [.run_cli()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L542) (16 connections)
- [export_evaluation_artifacts()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py#L40) (13 connections)
- [_run_cli()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py#L18) (8 connections)
- [test_e2e_evaluation.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py#L1) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/run_evaluation.py#L130) (6 connections)
- [source_hashes()](file:///home/holetown/resource_aware_exploration/scripts/build_knowledge_graph.py#L18) (5 connections)
- [test_visualize.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py#L1) (5 connections)
- [.test_non_finite_input_exit_code_1()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L623) (5 connections)
- [.test_start_inside_obstacle_exit_code_3()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L635) (5 connections)
- [.test_unreachable_goal_exit_code_3()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L649) (5 connections)
- [.test_valid_execution_with_allow_fixture_exit_code_0()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L664) (5 connections)
- [.test_zero_variance_input_exit_code_2()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L613) (5 connections)
- [test_e2e_cli_zero_variance_rejected()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py#L85) (5 connections)
- [test_export_evaluation_artifacts_generates_all_files()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py#L49) (5 connections)
- [test_visualize_invalid_costmap_raises()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py#L146) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/build_route_dataset.py#L50) (4 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/capture_landscape_runs.py#L79) (4 connections)
- [__init__.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/__init__.py#L1) (4 connections)
- [visualize.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py#L1) (4 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/run_corridor_session.py#L43) (4 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/split_capture_clean_segments.py#L57) (4 connections)
- [test_e2e_cli_live_evaluation_execution()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py#L36) (4 connections)
- *... and 71 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class TestCLIErrorHandlingStress {
        +test_adversarial_stress.py()
        +.run_cli()
        +.test_missing_input_path_exit_code_1()
        +.test_quarantined_input_exit_code_2()
        +.test_quarantined_weights_exit_code_2()
        +.test_invalid_start_format_exit_code_2()
        +.test_invalid_model_choice_exit_code_2()
        +.test_invalid_connectivity_choice_exit_code_2()
        +.test_out_of_bounds_start_exit_code_3()
        +.test_out_of_bounds_goal_exit_code_3()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/experiments/aerial_demo/spawn_fix/prepare_spawn.py](file:///home/holetown/resource_aware_exploration/experiments/aerial_demo/spawn_fix/prepare_spawn.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/__init__.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/__init__.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/run_evaluation.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/run_evaluation.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/__init__.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/__init__.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py)
- [/home/holetown/resource_aware_exploration/ml/terrain_costs/__init__.py](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/__init__.py)
- [/home/holetown/resource_aware_exploration/scripts/build_knowledge_graph.py](file:///home/holetown/resource_aware_exploration/scripts/build_knowledge_graph.py)
- [/home/holetown/resource_aware_exploration/scripts/build_route_dataset.py](file:///home/holetown/resource_aware_exploration/scripts/build_route_dataset.py)
- [/home/holetown/resource_aware_exploration/scripts/capture_landscape_runs.py](file:///home/holetown/resource_aware_exploration/scripts/capture_landscape_runs.py)
- [/home/holetown/resource_aware_exploration/scripts/imu_logger.py](file:///home/holetown/resource_aware_exploration/scripts/imu_logger.py)
- [/home/holetown/resource_aware_exploration/scripts/plot_wp5_expanded.py](file:///home/holetown/resource_aware_exploration/scripts/plot_wp5_expanded.py)
- [/home/holetown/resource_aware_exploration/scripts/run_corridor_session.py](file:///home/holetown/resource_aware_exploration/scripts/run_corridor_session.py)
- [/home/holetown/resource_aware_exploration/scripts/split_capture_clean_segments.py](file:///home/holetown/resource_aware_exploration/scripts/split_capture_clean_segments.py)
- [/home/holetown/resource_aware_exploration/scripts/survey_topview.py](file:///home/holetown/resource_aware_exploration/scripts/survey_topview.py)
- [/home/holetown/resource_aware_exploration/scripts/trim_to_clean_segment.py](file:///home/holetown/resource_aware_exploration/scripts/trim_to_clean_segment.py)

## Audit Trail

- EXTRACTED: 230 (58%)
- INFERRED: 166 (42%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

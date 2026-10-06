# [str & TestCLIErrorHandlingStress] Cluster

> 113 nodes · cohesion 0.03

## Key Concepts

- **str** (169 connections)
- [positive_control_pipeline.py](file:///home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py#L1) (20 connections)
- [test_positive_control_pipeline.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_positive_control_pipeline.py#L1) (19 connections)
- [TestCLIErrorHandlingStress](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L539) (16 connections)
- [.run_cli()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L542) (16 connections)
- [classify_point()](file:///home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py#L128) (11 connections)
- [log_entry()](file:///home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py#L241) (8 connections)
- [step_labels()](file:///home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py#L317) (8 connections)
- [_run_cli()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py#L18) (8 connections)
- [sh()](file:///home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py#L250) (7 connections)
- [test_e2e_evaluation.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py#L1) (6 connections)
- [cluster_bootstrap_rmse_mae()](file:///home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py#L197) (6 connections)
- [compute_labels()](file:///home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py#L156) (6 connections)
- [step_oracle()](file:///home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py#L355) (6 connections)
- [test_e2e_cli_live_evaluation_execution()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py#L36) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/tt_strip_stats.py#L39) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/build_route_dataset.py#L53) (5 connections)
- [reposition_viewport_over_spawn.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/reposition_viewport_over_spawn.py#L1) (5 connections)
- [enu_xy_to_ne()](file:///home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py#L80) (5 connections)
- [move_aside()](file:///home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py#L259) (5 connections)
- [step_models()](file:///home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py#L446) (5 connections)
- [.test_non_finite_input_exit_code_1()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L623) (5 connections)
- [.test_start_inside_obstacle_exit_code_3()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L635) (5 connections)
- [.test_unreachable_goal_exit_code_3()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L649) (5 connections)
- [.test_valid_execution_with_allow_fixture_exit_code_0()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L664) (5 connections)
- *... and 88 more nodes in this community*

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
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py)
- [/home/holetown/resource_aware_exploration/scripts/build_route_dataset.py](file:///home/holetown/resource_aware_exploration/scripts/build_route_dataset.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_exclude_samples.py](file:///home/holetown/resource_aware_exploration/scripts/pc_exclude_samples.py)
- [/home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py](file:///home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_positive_control_pipeline.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_positive_control_pipeline.py)
- [/home/holetown/resource_aware_exploration/scripts/tt_strip_stats.py](file:///home/holetown/resource_aware_exploration/scripts/tt_strip_stats.py)
- [/home/holetown/resource_aware_exploration/scripts/tt_summarize_runs.py](file:///home/holetown/resource_aware_exploration/scripts/tt_summarize_runs.py)
- [/home/holetown/resource_aware_exploration/simulation/hercules/cesium/reposition_viewport_over_spawn.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/reposition_viewport_over_spawn.py)

## Audit Trail

- EXTRACTED: 307 (56%)
- INFERRED: 246 (44%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

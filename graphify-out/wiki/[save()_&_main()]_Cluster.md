# [save() & main()] Cluster

> 70 nodes · cohesion 0.04

## Key Concepts

- [save()](file:///home/holetown/resource_aware_exploration/scripts/pc_figures.py#L38) (45 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py#L73) (17 connections)
- [TestCLIErrorHandlingStress](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L539) (16 connections)
- [.run_cli()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L542) (16 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/dinov3_demo/extract_features.py#L45) (8 connections)
- [_run_cli()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py#L18) (8 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/capture_rgb.py#L27) (7 connections)
- [test_demo.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/tests/test_demo.py#L1) (7 connections)
- [pc_figures.py](file:///home/holetown/resource_aware_exploration/scripts/pc_figures.py#L1) (7 connections)
- [test_e2e_evaluation.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py#L1) (6 connections)
- [decode_rgb()](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/capture_rgb.py#L13) (5 connections)
- [represent.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py#L1) (5 connections)
- [astar()](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py#L45) (5 connections)
- [cluster()](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py#L18) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/survey_topview.py#L46) (5 connections)
- [.test_non_finite_input_exit_code_1()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L623) (5 connections)
- [.test_start_inside_obstacle_exit_code_3()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L635) (5 connections)
- [.test_unreachable_goal_exit_code_3()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L649) (5 connections)
- [.test_valid_execution_with_allow_fixture_exit_code_0()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L664) (5 connections)
- [.test_zero_variance_input_exit_code_2()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L613) (5 connections)
- [test_e2e_cli_zero_variance_rejected()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py#L85) (5 connections)
- [extract_features.py](file:///home/holetown/resource_aware_exploration/scripts/dinov3_demo/extract_features.py#L1) (4 connections)
- [fig_registration()](file:///home/holetown/resource_aware_exploration/scripts/pc_figures.py#L69) (4 connections)
- [fig_scatter()](file:///home/holetown/resource_aware_exploration/scripts/pc_figures.py#L119) (4 connections)
- [font()](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py#L68) (4 connections)
- *... and 45 more nodes in this community*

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

- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py)
- [/home/holetown/resource_aware_exploration/scripts/aerial_demo/capture_rgb.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/capture_rgb.py)
- [/home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py)
- [/home/holetown/resource_aware_exploration/scripts/aerial_demo/tests/test_demo.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/tests/test_demo.py)
- [/home/holetown/resource_aware_exploration/scripts/dinov3_demo/extract_features.py](file:///home/holetown/resource_aware_exploration/scripts/dinov3_demo/extract_features.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_figures.py](file:///home/holetown/resource_aware_exploration/scripts/pc_figures.py)
- [/home/holetown/resource_aware_exploration/scripts/survey_topview.py](file:///home/holetown/resource_aware_exploration/scripts/survey_topview.py)

## Audit Trail

- EXTRACTED: 188 (64%)
- INFERRED: 105 (36%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

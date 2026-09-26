# [save() & TestCLIErrorHandlingStress] Cluster

> 53 nodes · cohesion 0.06

## Key Concepts

- [save()](file:///home/holetown/resource_aware_exploration/scripts/plot_wp5_expanded.py#L49) (35 connections)
- [TestCLIErrorHandlingStress](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L539) (16 connections)
- [.run_cli()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L542) (16 connections)
- [annotate()](file:///home/holetown/resource_aware_exploration/scripts/check_homography_alignment.py#L179) (8 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/dinov3_demo/extract_features.py#L45) (7 connections)
- [plot_wp5_expanded.py](file:///home/holetown/resource_aware_exploration/scripts/plot_wp5_expanded.py#L1) (6 connections)
- [fig_bars()](file:///home/holetown/resource_aware_exploration/scripts/plot_wp5_expanded.py#L55) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/overlay_labels_on_frames.py#L38) (5 connections)
- [fig_diagnostics()](file:///home/holetown/resource_aware_exploration/scripts/plot_wp5_expanded.py#L126) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/plot_wp5_expanded.py#L170) (5 connections)
- [.test_non_finite_input_exit_code_1()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L623) (5 connections)
- [.test_start_inside_obstacle_exit_code_3()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L635) (5 connections)
- [.test_unreachable_goal_exit_code_3()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L649) (5 connections)
- [.test_valid_execution_with_allow_fixture_exit_code_0()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L664) (5 connections)
- [.test_zero_variance_input_exit_code_2()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L613) (5 connections)
- [extract_features.py](file:///home/holetown/resource_aware_exploration/scripts/dinov3_demo/extract_features.py#L1) (4 connections)
- [fig_scatter()](file:///home/holetown/resource_aware_exploration/scripts/plot_wp5_expanded.py#L89) (4 connections)
- [overlay_labels_on_frames.py](file:///home/holetown/resource_aware_exploration/scripts/overlay_labels_on_frames.py#L1) (3 connections)
- [colour()](file:///home/holetown/resource_aware_exploration/scripts/overlay_labels_on_frames.py#L28) (3 connections)
- [style()](file:///home/holetown/resource_aware_exploration/scripts/plot_wp5_expanded.py#L36) (3 connections)
- [get_image()](file:///home/holetown/resource_aware_exploration/scripts/run_cesium_cold_test.py#L7) (3 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/run_cesium_cold_test.py#L12) (3 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/survey_topview.py#L38) (3 connections)
- [.test_invalid_connectivity_choice_exit_code_2()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L586) (3 connections)
- [.test_invalid_model_choice_exit_code_2()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L580) (3 connections)
- *... and 28 more nodes in this community*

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
- [/home/holetown/resource_aware_exploration/scripts/check_homography_alignment.py](file:///home/holetown/resource_aware_exploration/scripts/check_homography_alignment.py)
- [/home/holetown/resource_aware_exploration/scripts/dinov3_demo/extract_features.py](file:///home/holetown/resource_aware_exploration/scripts/dinov3_demo/extract_features.py)
- [/home/holetown/resource_aware_exploration/scripts/overlay_labels_on_frames.py](file:///home/holetown/resource_aware_exploration/scripts/overlay_labels_on_frames.py)
- [/home/holetown/resource_aware_exploration/scripts/plot_wp5_expanded.py](file:///home/holetown/resource_aware_exploration/scripts/plot_wp5_expanded.py)
- [/home/holetown/resource_aware_exploration/scripts/run_cesium_cold_test.py](file:///home/holetown/resource_aware_exploration/scripts/run_cesium_cold_test.py)
- [/home/holetown/resource_aware_exploration/scripts/survey_topview.py](file:///home/holetown/resource_aware_exploration/scripts/survey_topview.py)

## Audit Trail

- EXTRACTED: 150 (70%)
- INFERRED: 63 (30%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

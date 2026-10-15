# [str & load_dino_costmap()] Cluster

> 201 nodes · cohesion 0.02

## Key Concepts

- **str** (240 connections)
- [.save()](file:///home/holetown/resource_aware_exploration/ml/exploration/online.py#L75) (46 connections)
- [load_dino_costmap()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py#L134) (30 connections)
- [positive_control_pipeline.py](file:///home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py#L1) (21 connections)
- [test_positive_control_pipeline.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_positive_control_pipeline.py#L1) (19 connections)
- [TestCLIErrorHandlingStress](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L539) (16 connections)
- [.run_cli()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L542) (16 connections)
- [export_evaluation_artifacts()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py#L40) (16 connections)
- [classify_point()](file:///home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py#L136) (11 connections)
- [test_costmap.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_costmap.py#L1) (10 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/dinov3_demo/extract_features.py#L45) (8 connections)
- [log_entry()](file:///home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py#L249) (8 connections)
- [step_labels()](file:///home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py#L325) (8 connections)
- [TestInputShapeAndAnomalyStress](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L264) (8 connections)
- [TestZeroVarianceStress](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L59) (8 connections)
- [_run_cli()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py#L18) (8 connections)
- [test_export_evaluation_artifacts_generates_all_files()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py#L49) (8 connections)
- [build_week10_from_week08.py](file:///home/holetown/resource_aware_exploration/docs/reports/presentations/build_week10_from_week08.py#L1) (7 connections)
- [sh()](file:///home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py#L258) (7 connections)
- [main()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/run_evaluation.py#L130) (7 connections)
- [test_views_field_and_dino_path_with_stub()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py#L133) (7 connections)
- [source_hashes()](file:///home/holetown/resource_aware_exploration/scripts/build_knowledge_graph.py#L18) (6 connections)
- [costmap.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py#L1) (6 connections)
- [test_e2e_evaluation.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py#L1) (6 connections)
- [cluster_bootstrap_rmse_mae()](file:///home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py#L205) (6 connections)
- *... and 176 more nodes in this community*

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
    class TestInputShapeAndAnomalyStress {
        +test_adversarial_stress.py()
        +.test_non_square_token_counts_raise_runtime_error()
        +.test_unsupported_tensor_dimensions()
        +.test_nan_and_inf_detection()
        +.test_out_of_range_costs_clipping()
        +.test_quarantine_path_strictly_prohibited()
        +.test_fixture_without_allow_fixture_prohibited()
    }
    class TestZeroVarianceStress {
        +test_adversarial_stress.py()
        +.test_strictly_flat_arrays_rejected()
        +.test_std_below_min_acceptable_variance_rejected()
        +.test_std_exactly_at_threshold_rejected()
        +.test_single_pixel_perturbation_rejected()
        +.test_out_of_bounds_clipping_to_constant_rejected()
        +.test_valid_variance_accepted()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/docs/reports/presentations/build_week10_from_week08.py](file:///home/holetown/resource_aware_exploration/docs/reports/presentations/build_week10_from_week08.py)
- [/home/holetown/resource_aware_exploration/experiments/aerial_demo/spawn_fix/prepare_spawn.py](file:///home/holetown/resource_aware_exploration/experiments/aerial_demo/spawn_fix/prepare_spawn.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/__init__.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/__init__.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/run_evaluation.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/run_evaluation.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_costmap.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_costmap.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py)
- [/home/holetown/resource_aware_exploration/ml/costmap/costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py)
- [/home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/online.py](file:///home/holetown/resource_aware_exploration/ml/exploration/online.py)
- [/home/holetown/resource_aware_exploration/scripts/build_knowledge_graph.py](file:///home/holetown/resource_aware_exploration/scripts/build_knowledge_graph.py)
- [/home/holetown/resource_aware_exploration/scripts/build_route_dataset.py](file:///home/holetown/resource_aware_exploration/scripts/build_route_dataset.py)
- [/home/holetown/resource_aware_exploration/scripts/dinov3_demo/extract_features.py](file:///home/holetown/resource_aware_exploration/scripts/dinov3_demo/extract_features.py)
- [/home/holetown/resource_aware_exploration/scripts/expand_views.py](file:///home/holetown/resource_aware_exploration/scripts/expand_views.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_exclude_samples.py](file:///home/holetown/resource_aware_exploration/scripts/pc_exclude_samples.py)
- [/home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py](file:///home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py)

## Audit Trail

- EXTRACTED: 497 (52%)
- INFERRED: 466 (48%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

# [save() & load_dino_costmap()] Cluster

> 154 nodes · cohesion 0.02

## Key Concepts

- [save()](file:///home/holetown/resource_aware_exploration/scripts/pc_figures.py#L38) (45 connections)
- [load_dino_costmap()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py#L134) (30 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py#L73) (17 connections)
- [TestCLIErrorHandlingStress](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L539) (16 connections)
- [.run_cli()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L542) (16 connections)
- [export_evaluation_artifacts()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py#L40) (16 connections)
- [test_costmap.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_costmap.py#L1) (10 connections)
- [stitch_costmap_patches()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py#L42) (9 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/dinov3_demo/extract_features.py#L45) (8 connections)
- [TestInputShapeAndAnomalyStress](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L264) (8 connections)
- [TestZeroVarianceStress](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L59) (8 connections)
- [test_export_evaluation_artifacts_generates_all_files()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py#L49) (8 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/capture_rgb.py#L27) (7 connections)
- [test_adversarial_stress.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L1) (7 connections)
- [test_demo.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/tests/test_demo.py#L1) (7 connections)
- [pc_figures.py](file:///home/holetown/resource_aware_exploration/scripts/pc_figures.py#L1) (7 connections)
- [main()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/run_evaluation.py#L130) (7 connections)
- [TestMultiPatchStitchingStress](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L136) (7 connections)
- [costmap.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py#L1) (6 connections)
- [decode_rgb()](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/capture_rgb.py#L13) (5 connections)
- [test_visualize.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py#L1) (5 connections)
- [represent.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py#L1) (5 connections)
- [astar()](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py#L45) (5 connections)
- [cluster()](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py#L18) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/survey_topview.py#L46) (5 connections)
- *... and 129 more nodes in this community*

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
    class TestMultiPatchStitchingStress {
        +test_adversarial_stress.py()
        +.test_disjoint_patches_unobserved_masking()
        +.test_non_overlapping_abutting_bounding_boxes()
        +.test_negative_world_coordinates()
        +.test_multi_patch_weighted_accumulation_accuracy()
        +.test_stitching_invalid_inputs_raise_value_error()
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

- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/__init__.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/__init__.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/run_evaluation.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/run_evaluation.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_costmap.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_costmap.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py)
- [/home/holetown/resource_aware_exploration/ml/costmap/costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py)
- [/home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py)
- [/home/holetown/resource_aware_exploration/scripts/aerial_demo/capture_rgb.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/capture_rgb.py)
- [/home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py)
- [/home/holetown/resource_aware_exploration/scripts/aerial_demo/tests/test_demo.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/tests/test_demo.py)
- [/home/holetown/resource_aware_exploration/scripts/dinov3_demo/extract_features.py](file:///home/holetown/resource_aware_exploration/scripts/dinov3_demo/extract_features.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_figures.py](file:///home/holetown/resource_aware_exploration/scripts/pc_figures.py)
- [/home/holetown/resource_aware_exploration/scripts/survey_topview.py](file:///home/holetown/resource_aware_exploration/scripts/survey_topview.py)

## Audit Trail

- EXTRACTED: 358 (64%)
- INFERRED: 200 (36%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

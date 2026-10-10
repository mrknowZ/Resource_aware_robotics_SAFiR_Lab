# [str & path] Cluster

> 354 nodes · cohesion 0.01

## Key Concepts

- **str** (186 connections)
- [path](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L3) (147 connections)
- [OPEN](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L13) (119 connections)
- [load()](file:///home/holetown/resource_aware_exploration/scripts/field/analyze_outdoor_session.py#L39) (53 connections)
- [save()](file:///home/holetown/resource_aware_exploration/scripts/pc_figures.py#L30) (44 connections)
- [convert()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py#L532) (40 connections)
- [write()](file:///home/holetown/resource_aware_exploration/scripts/pair_view_datasets.py#L25) (34 connections)
- [load_dino_costmap()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py#L134) (30 connections)
- [close()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_validate_j100.py#L38) (29 connections)
- [hercules_import.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py#L1) (26 connections)
- [build_images_manifest()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py#L401) (21 connections)
- [export_evaluation_artifacts()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py#L40) (17 connections)
- [make_hercules_fixture()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/hercules_fixture.py#L25) (15 connections)
- [load_nadir_camera_intrinsics()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py#L225) (12 connections)
- [test_hercules_import.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_hercules_import.py#L1) (12 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/real_costmap_routes.py#L40) (12 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/autonomous_avoid_capture.py#L79) (11 connections)
- [import_scripted_capture.py](file:///home/holetown/resource_aware_exploration/scripts/import_scripted_capture.py#L1) (11 connections)
- [stage()](file:///home/holetown/resource_aware_exploration/scripts/import_scripted_capture.py#L256) (11 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/analyze_outdoor_session.py#L71) (10 connections)
- [grab()](file:///home/holetown/resource_aware_exploration/scripts/check_homography_alignment.py#L187) (10 connections)
- [test_costmap.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_costmap.py#L1) (10 connections)
- [blur_ablation.py](file:///home/holetown/resource_aware_exploration/scripts/blur_ablation.py#L1) (10 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/import_scripted_capture.py#L375) (10 connections)
- [preflight()](file:///home/holetown/resource_aware_exploration/scripts/import_scripted_capture.py#L307) (10 connections)
- *... and 329 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class TestArtifactValidation {
        +test_adversarial_stress.py()
        +.test_existing_results_json_schema()
        +.test_existing_results_png_dpi_and_dimensions()
        +.test_existing_results_latex_table_syntax()
        +.test_artifact_export_with_varied_parameters()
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

- [/home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/run_evaluation.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/run_evaluation.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_costmap.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_costmap.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/front_bev.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/front_bev.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/hercules_fixture.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/hercules_fixture.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_hercules_import.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_hercules_import.py)
- [/home/holetown/resource_aware_exploration/ml/traversability/baseline.py](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/launch/terrain.launch.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/launch/terrain.launch.py)
- [/home/holetown/resource_aware_exploration/scripts/analyze_drive_test.py](file:///home/holetown/resource_aware_exploration/scripts/analyze_drive_test.py)
- [/home/holetown/resource_aware_exploration/scripts/autonomous_avoid_capture.py](file:///home/holetown/resource_aware_exploration/scripts/autonomous_avoid_capture.py)
- [/home/holetown/resource_aware_exploration/scripts/blur_ablation.py](file:///home/holetown/resource_aware_exploration/scripts/blur_ablation.py)
- [/home/holetown/resource_aware_exploration/scripts/build_costmap.py](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py)
- [/home/holetown/resource_aware_exploration/scripts/build_front_dataset.py](file:///home/holetown/resource_aware_exploration/scripts/build_front_dataset.py)

## Audit Trail

- EXTRACTED: 796 (40%)
- INFERRED: 1182 (60%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

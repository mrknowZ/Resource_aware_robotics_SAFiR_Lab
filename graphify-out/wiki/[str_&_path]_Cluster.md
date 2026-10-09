# [str & path] Cluster

> 362 nodes · cohesion 0.01

## Key Concepts

- **str** (177 connections)
- [path](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L3) (136 connections)
- [OPEN](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L13) (106 connections)
- **ValueError** (100 connections)
- [load()](file:///home/holetown/resource_aware_exploration/scripts/field/analyze_outdoor_session.py#L39) (44 connections)
- [save()](file:///home/holetown/resource_aware_exploration/scripts/pc_figures.py#L30) (44 connections)
- [convert()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py#L532) (40 connections)
- [sha256()](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py#L12) (35 connections)
- [write()](file:///home/holetown/resource_aware_exploration/scripts/pair_view_datasets.py#L25) (33 connections)
- [close()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_validate_j100.py#L38) (27 connections)
- [hercules_import.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py#L1) (26 connections)
- [build_images_manifest()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py#L401) (21 connections)
- [trajectory_test.py](file:///home/holetown/resource_aware_exploration/scripts/trajectory_test.py#L1) (19 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py#L73) (17 connections)
- [export_evaluation_artifacts()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py#L40) (17 connections)
- [make_hercules_fixture()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/hercules_fixture.py#L25) (15 connections)
- [test_tilt_projection.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_tilt_projection.py#L1) (14 connections)
- [cmd_run()](file:///home/holetown/resource_aware_exploration/scripts/trajectory_test.py#L289) (14 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/drone_tilt_registration_check.py#L88) (13 connections)
- [inspect_bag()](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py#L35) (12 connections)
- [load_nadir_camera_intrinsics()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py#L225) (12 connections)
- [nadir_world_to_pixel()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py#L263) (12 connections)
- [test_hercules_import.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_hercules_import.py#L1) (12 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/autonomous_avoid_capture.py#L79) (11 connections)
- [tilted_world_to_pixel()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py#L338) (11 connections)
- *... and 337 more nodes in this community*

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
    class CostMap {
        +trajectory_test.py()
        +.__init__()
        +.corridor()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/run_evaluation.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/run_evaluation.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/front_bev.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/front_bev.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/hercules_fixture.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/hercules_fixture.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_hercules_import.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_hercules_import.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_tilt_projection.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_tilt_projection.py)
- [/home/holetown/resource_aware_exploration/ml/data_readiness/audit.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py)
- [/home/holetown/resource_aware_exploration/ml/data_readiness/tests/test_audit.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/tests/test_audit.py)
- [/home/holetown/resource_aware_exploration/ml/dinov2/regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py)
- [/home/holetown/resource_aware_exploration/ml/traversability/baseline.py](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/launch/terrain.launch.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/launch/terrain.launch.py)
- [/home/holetown/resource_aware_exploration/scripts/aerial_demo/capture_rgb.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/capture_rgb.py)
- [/home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py)
- [/home/holetown/resource_aware_exploration/scripts/aerial_demo/tests/test_demo.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/tests/test_demo.py)

## Audit Trail

- EXTRACTED: 886 (41%)
- INFERRED: 1297 (59%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

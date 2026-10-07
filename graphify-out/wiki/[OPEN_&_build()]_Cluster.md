# [OPEN & build()] Cluster

> 120 nodes · cohesion 0.03

## Key Concepts

- [OPEN](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L13) (89 connections)
- [build()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L123) (34 connections)
- [write()](file:///home/holetown/resource_aware_exploration/scripts/pair_view_datasets.py#L25) (33 connections)
- [make_fixture()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/fixture.py#L11) (22 connections)
- [test_pipeline.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_pipeline.py#L1) (19 connections)
- [aligned_patch()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L45) (13 connections)
- [pipeline.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L1) (10 connections)
- [validate_splits()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L101) (10 connections)
- [signal()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_pipeline.py#L35) (9 connections)
- [.test_artifact_export_with_varied_parameters()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L495) (8 connections)
- [test_final_checkpoint_roundtrip_through_build_costmap()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_final_train.py#L45) (8 connections)
- [test_adversarial_stress.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L1) (7 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/imu_logger.py#L47) (7 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/lidar_logger.py#L42) (7 connections)
- [read_csv()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L118) (7 connections)
- [window_labels()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L72) (7 connections)
- [test_view_ranking_projects_xy_not_yx()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_pipeline.py#L110) (7 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/wheel_energy_logger.py#L26) (7 connections)
- [coexistence_probe.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py#L1) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/pc_contact_sheet.py#L48) (6 connections)
- [check_one()](file:///home/holetown/resource_aware_exploration/scripts/pc_registration_check.py#L56) (6 connections)
- [interpolate_pose()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L30) (6 connections)
- [time_series()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L23) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/record_human_drive.py#L40) (6 connections)
- [TestArtifactValidation](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L436) (6 connections)
- *... and 95 more nodes in this community*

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
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/fixture.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/fixture.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_pipeline.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_pipeline.py)
- [/home/holetown/resource_aware_exploration/scripts/capture_recorder.py](file:///home/holetown/resource_aware_exploration/scripts/capture_recorder.py)
- [/home/holetown/resource_aware_exploration/scripts/colour_ridge_baseline.py](file:///home/holetown/resource_aware_exploration/scripts/colour_ridge_baseline.py)
- [/home/holetown/resource_aware_exploration/scripts/front_camera_logger.py](file:///home/holetown/resource_aware_exploration/scripts/front_camera_logger.py)
- [/home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/diagnose_and_set_spawn.py](file:///home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/diagnose_and_set_spawn.py)
- [/home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/monitor_spawn_agent.py](file:///home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/monitor_spawn_agent.py)
- [/home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/step_by_step_solve.py](file:///home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/step_by_step_solve.py)
- [/home/holetown/resource_aware_exploration/scripts/imu_logger.py](file:///home/holetown/resource_aware_exploration/scripts/imu_logger.py)
- [/home/holetown/resource_aware_exploration/scripts/lidar_logger.py](file:///home/holetown/resource_aware_exploration/scripts/lidar_logger.py)
- [/home/holetown/resource_aware_exploration/scripts/pair_view_datasets.py](file:///home/holetown/resource_aware_exploration/scripts/pair_view_datasets.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_contact_sheet.py](file:///home/holetown/resource_aware_exploration/scripts/pc_contact_sheet.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_registration_check.py](file:///home/holetown/resource_aware_exploration/scripts/pc_registration_check.py)
- [/home/holetown/resource_aware_exploration/scripts/record_human_drive.py](file:///home/holetown/resource_aware_exploration/scripts/record_human_drive.py)
- [/home/holetown/resource_aware_exploration/scripts/run_cesium_cold_test.py](file:///home/holetown/resource_aware_exploration/scripts/run_cesium_cold_test.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_paper_final_train.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_final_train.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py)

## Audit Trail

- EXTRACTED: 283 (47%)
- INFERRED: 319 (53%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

# [OPEN & save()] Cluster

> 158 nodes · cohesion 0.02

## Key Concepts

- [OPEN](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L13) (87 connections)
- [save()](file:///home/holetown/resource_aware_exploration/scripts/pc_figures.py#L30) (44 connections)
- [load()](file:///home/holetown/resource_aware_exploration/scripts/field/analyze_outdoor_session.py#L39) (34 connections)
- [build()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L123) (34 connections)
- [write()](file:///home/holetown/resource_aware_exploration/scripts/pair_view_datasets.py#L25) (33 connections)
- [make_fixture()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/fixture.py#L11) (22 connections)
- [test_pipeline.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_pipeline.py#L1) (19 connections)
- [export_evaluation_artifacts()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py#L40) (17 connections)
- [aligned_patch()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L45) (13 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/autonomous_avoid_capture.py#L79) (11 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/analyze_outdoor_session.py#L71) (10 connections)
- [pipeline.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L1) (10 connections)
- [signal()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_pipeline.py#L35) (9 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/dinov3_demo/extract_features.py#L45) (8 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/record_manual_drive_capture.py#L46) (8 connections)
- [.test_artifact_export_with_varied_parameters()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L495) (8 connections)
- [test_final_checkpoint_roundtrip_through_build_costmap()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_final_train.py#L45) (8 connections)
- [test_adversarial_stress.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L1) (7 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/imu_logger.py#L47) (7 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/lidar_logger.py#L42) (7 connections)
- [read_csv()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L118) (7 connections)
- [window_labels()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L72) (7 connections)
- [test_views_field_and_dino_path_with_stub()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py#L133) (7 connections)
- [test_view_ranking_projects_xy_not_yx()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_pipeline.py#L110) (7 connections)
- [test_export_evaluation_artifacts_generates_all_files()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py#L49) (7 connections)
- *... and 133 more nodes in this community*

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
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/fixture.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/fixture.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_pipeline.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_pipeline.py)
- [/home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py)
- [/home/holetown/resource_aware_exploration/scripts/autonomous_avoid_capture.py](file:///home/holetown/resource_aware_exploration/scripts/autonomous_avoid_capture.py)
- [/home/holetown/resource_aware_exploration/scripts/capture_recorder.py](file:///home/holetown/resource_aware_exploration/scripts/capture_recorder.py)
- [/home/holetown/resource_aware_exploration/scripts/dinov3_demo/extract_features.py](file:///home/holetown/resource_aware_exploration/scripts/dinov3_demo/extract_features.py)
- [/home/holetown/resource_aware_exploration/scripts/field/analyze_outdoor_session.py](file:///home/holetown/resource_aware_exploration/scripts/field/analyze_outdoor_session.py)
- [/home/holetown/resource_aware_exploration/scripts/field/drone_lane.py](file:///home/holetown/resource_aware_exploration/scripts/field/drone_lane.py)
- [/home/holetown/resource_aware_exploration/scripts/front_camera_logger.py](file:///home/holetown/resource_aware_exploration/scripts/front_camera_logger.py)
- [/home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/diagnose_and_set_spawn.py](file:///home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/diagnose_and_set_spawn.py)
- [/home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/monitor_spawn_agent.py](file:///home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/monitor_spawn_agent.py)
- [/home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/step_by_step_solve.py](file:///home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/step_by_step_solve.py)
- [/home/holetown/resource_aware_exploration/scripts/imu_logger.py](file:///home/holetown/resource_aware_exploration/scripts/imu_logger.py)
- [/home/holetown/resource_aware_exploration/scripts/lidar_logger.py](file:///home/holetown/resource_aware_exploration/scripts/lidar_logger.py)
- [/home/holetown/resource_aware_exploration/scripts/pair_view_datasets.py](file:///home/holetown/resource_aware_exploration/scripts/pair_view_datasets.py)

## Audit Trail

- EXTRACTED: 362 (45%)
- INFERRED: 442 (55%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

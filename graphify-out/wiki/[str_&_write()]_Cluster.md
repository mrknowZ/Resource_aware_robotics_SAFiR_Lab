# [str & write()] Cluster

> 155 nodes · cohesion 0.02

## Key Concepts

- **str** (166 connections)
- [write()](file:///home/holetown/resource_aware_exploration/scripts/pair_view_datasets.py#L25) (33 connections)
- [positive_control_pipeline.py](file:///home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py#L1) (20 connections)
- [test_positive_control_pipeline.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_positive_control_pipeline.py#L1) (19 connections)
- [export_evaluation_artifacts()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py#L40) (15 connections)
- [classify_point()](file:///home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py#L128) (11 connections)
- [blur_ablation.py](file:///home/holetown/resource_aware_exploration/scripts/blur_ablation.py#L1) (10 connections)
- [make_table()](file:///home/holetown/resource_aware_exploration/scripts/blur_ablation.py#L95) (8 connections)
- [_run_cli()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py#L18) (8 connections)
- [log_entry()](file:///home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py#L241) (7 connections)
- [sh()](file:///home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py#L250) (7 connections)
- [step_labels()](file:///home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py#L317) (7 connections)
- [cmd_run()](file:///home/holetown/resource_aware_exploration/scripts/blur_ablation.py#L127) (6 connections)
- [ground_pixel_height()](file:///home/holetown/resource_aware_exploration/scripts/blur_ablation.py#L37) (6 connections)
- [test_e2e_evaluation.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py#L1) (6 connections)
- [check_and_fix_tileset_collision.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/check_and_fix_tileset_collision.py#L1) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/imu_logger.py#L47) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/lidar_logger.py#L42) (6 connections)
- [cluster_bootstrap_rmse_mae()](file:///home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py#L197) (6 connections)
- [compute_labels()](file:///home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py#L156) (6 connections)
- [step_oracle()](file:///home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py#L355) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/record_manual_drive_capture.py#L46) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/run_evaluation.py#L130) (6 connections)
- [test_export_evaluation_artifacts_generates_all_files()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py#L49) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/blur_ablation.py#L203) (5 connections)
- *... and 130 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Handler {
        +resource_dashboard.py()
        +.log_message()
        +.do_GET()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/experiments/aerial_demo/spawn_fix/prepare_spawn.py](file:///home/holetown/resource_aware_exploration/experiments/aerial_demo/spawn_fix/prepare_spawn.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/run_evaluation.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/run_evaluation.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py)
- [/home/holetown/resource_aware_exploration/scripts/blur_ablation.py](file:///home/holetown/resource_aware_exploration/scripts/blur_ablation.py)
- [/home/holetown/resource_aware_exploration/scripts/build_knowledge_graph.py](file:///home/holetown/resource_aware_exploration/scripts/build_knowledge_graph.py)
- [/home/holetown/resource_aware_exploration/scripts/build_route_dataset.py](file:///home/holetown/resource_aware_exploration/scripts/build_route_dataset.py)
- [/home/holetown/resource_aware_exploration/scripts/capture_recorder.py](file:///home/holetown/resource_aware_exploration/scripts/capture_recorder.py)
- [/home/holetown/resource_aware_exploration/scripts/expand_views.py](file:///home/holetown/resource_aware_exploration/scripts/expand_views.py)
- [/home/holetown/resource_aware_exploration/scripts/field/drone_lane.py](file:///home/holetown/resource_aware_exploration/scripts/field/drone_lane.py)
- [/home/holetown/resource_aware_exploration/scripts/imu_logger.py](file:///home/holetown/resource_aware_exploration/scripts/imu_logger.py)
- [/home/holetown/resource_aware_exploration/scripts/lidar_logger.py](file:///home/holetown/resource_aware_exploration/scripts/lidar_logger.py)
- [/home/holetown/resource_aware_exploration/scripts/pair_view_datasets.py](file:///home/holetown/resource_aware_exploration/scripts/pair_view_datasets.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_exclude_samples.py](file:///home/holetown/resource_aware_exploration/scripts/pc_exclude_samples.py)
- [/home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py](file:///home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py)
- [/home/holetown/resource_aware_exploration/scripts/record_manual_drive_capture.py](file:///home/holetown/resource_aware_exploration/scripts/record_manual_drive_capture.py)
- [/home/holetown/resource_aware_exploration/scripts/resource_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py)
- [/home/holetown/resource_aware_exploration/scripts/split_capture_clean_segments.py](file:///home/holetown/resource_aware_exploration/scripts/split_capture_clean_segments.py)
- [/home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py)

## Audit Trail

- EXTRACTED: 393 (55%)
- INFERRED: 320 (45%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

# [str & OPEN] Cluster

> 316 nodes · cohesion 0.01

## Key Concepts

- **str** (213 connections)
- [OPEN](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L13) (165 connections)
- [path](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L3) (157 connections)
- [load()](file:///home/holetown/resource_aware_exploration/scripts/field/audit_sites_driving.py#L41) (85 connections)
- [.update()](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L321) (75 connections)
- [sha256()](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py#L12) (40 connections)
- [read_table()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_lane.py#L457) (37 connections)
- [write()](file:///home/holetown/resource_aware_exploration/scripts/pair_view_datasets.py#L25) (34 connections)
- [norm()](file:///home/holetown/resource_aware_exploration/scripts/field/check_registration_bev.py#L42) (32 connections)
- [.pose()](file:///home/holetown/resource_aware_exploration/scripts/field/check_front_camera_calibration.py#L49) (17 connections)
- [export_evaluation_artifacts()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py#L40) (17 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/compare_front_drone_pixels.py#L75) (15 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/strip_align_front_drone.py#L42) (14 connections)
- [inspect_bag()](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py#L35) (13 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/check_front_camera_calibration.py#L67) (13 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_dem.py#L53) (12 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/real_costmap_routes.py#L40) (12 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/autonomous_avoid_capture.py#L79) (11 connections)
- [grab()](file:///home/holetown/resource_aware_exploration/scripts/check_homography_alignment.py#L187) (11 connections)
- [camera_pose()](file:///home/holetown/resource_aware_exploration/scripts/field/front_camera_model.py#L52) (11 connections)
- [load_calib()](file:///home/holetown/resource_aware_exploration/scripts/field/front_camera_model.py#L37) (11 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/refine_registration_paint.py#L38) (11 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/check_registration_bev.py#L47) (10 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/cut_drone_patches.py#L72) (10 connections)
- [blur_ablation.py](file:///home/holetown/resource_aware_exploration/scripts/blur_ablation.py#L1) (10 connections)
- *... and 291 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Rec {
        +check_front_camera_calibration.py()
        +.__init__()
        +.pose()
        +.img()
        +.straight()
    }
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
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/front_bev.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/front_bev.py)
- [/home/holetown/resource_aware_exploration/ml/data_readiness/audit.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py)
- [/home/holetown/resource_aware_exploration/ml/data_readiness/tests/test_audit.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/tests/test_audit.py)
- [/home/holetown/resource_aware_exploration/ml/dinov2/regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/launch/terrain.launch.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/launch/terrain.launch.py)
- [/home/holetown/resource_aware_exploration/scripts/aerial_demo/capture_rgb.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/capture_rgb.py)
- [/home/holetown/resource_aware_exploration/scripts/analyze_drive_test.py](file:///home/holetown/resource_aware_exploration/scripts/analyze_drive_test.py)
- [/home/holetown/resource_aware_exploration/scripts/autonomous_avoid_capture.py](file:///home/holetown/resource_aware_exploration/scripts/autonomous_avoid_capture.py)
- [/home/holetown/resource_aware_exploration/scripts/blur_ablation.py](file:///home/holetown/resource_aware_exploration/scripts/blur_ablation.py)
- [/home/holetown/resource_aware_exploration/scripts/build_costmap.py](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py)
- [/home/holetown/resource_aware_exploration/scripts/build_front_dataset.py](file:///home/holetown/resource_aware_exploration/scripts/build_front_dataset.py)
- [/home/holetown/resource_aware_exploration/scripts/build_knowledge_graph.py](file:///home/holetown/resource_aware_exploration/scripts/build_knowledge_graph.py)
- [/home/holetown/resource_aware_exploration/scripts/build_route_dataset.py](file:///home/holetown/resource_aware_exploration/scripts/build_route_dataset.py)
- [/home/holetown/resource_aware_exploration/scripts/capture_recorder.py](file:///home/holetown/resource_aware_exploration/scripts/capture_recorder.py)
- [/home/holetown/resource_aware_exploration/scripts/check_homography_alignment.py](file:///home/holetown/resource_aware_exploration/scripts/check_homography_alignment.py)

## Audit Trail

- EXTRACTED: 649 (31%)
- INFERRED: 1427 (69%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

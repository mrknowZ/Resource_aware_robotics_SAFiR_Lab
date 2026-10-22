# [str & OPEN] Cluster

> 391 nodes · cohesion 0.01

## Key Concepts

- **str** (253 connections)
- [OPEN](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L13) (199 connections)
- [guard_outputs()](file:///home/holetown/resource_aware_exploration/scripts/field/output_safety.py#L10) (110 connections)
- [output_safety.py](file:///home/holetown/resource_aware_exploration/scripts/field/output_safety.py#L1) (109 connections)
- [load()](file:///home/holetown/resource_aware_exploration/ml/exploration/online.py#L82) (109 connections)
- [.update()](file:///home/holetown/resource_aware_exploration/ml/exploration/online.py#L33) (80 connections)
- [add_overwrite_argument()](file:///home/holetown/resource_aware_exploration/scripts/field/output_safety.py#L21) (78 connections)
- [read_table()](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py#L59) (41 connections)
- [norm()](file:///home/holetown/resource_aware_exploration/scripts/field/check_registration_bev.py#L50) (34 connections)
- [consume_overwrite_flag()](file:///home/holetown/resource_aware_exploration/scripts/field/output_safety.py#L25) (24 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/build_trajectory_labels.py#L120) (21 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/real_costmap_routes.py#L49) (19 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/compare_front_drone_pixels.py#L83) (17 connections)
- [load_calib()](file:///home/holetown/resource_aware_exploration/scripts/field/front_camera_model.py#L37) (17 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/strip_align_front_drone.py#L50) (16 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/check_front_camera_calibration.py#L75) (15 connections)
- [camera_pose()](file:///home/holetown/resource_aware_exploration/scripts/field/front_camera_model.py#L66) (15 connections)
- [collect()](file:///home/holetown/resource_aware_exploration/scripts/bootstrap_eval.py#L44) (14 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_dem.py#L61) (14 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/raw_image_dataset.py#L163) (14 connections)
- [grab()](file:///home/holetown/resource_aware_exploration/scripts/media/record_screen.py#L24) (14 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py#L104) (13 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/cut_drone_patches.py#L81) (13 connections)
- [mlp_head()](file:///home/holetown/resource_aware_exploration/scripts/field/dino_whole_frame.py#L172) (13 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/build_fused_view_dataset.py#L32) (12 connections)
- *... and 366 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Lidar {
        +build_trajectory_labels.py()
        +.__init__()
        +.scan()
        +.unit()
    }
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
- [/home/holetown/resource_aware_exploration/docs/reports/presentations/final_2026-10_src/build.py](file:///home/holetown/resource_aware_exploration/docs/reports/presentations/final_2026-10_src/build.py)
- [/home/holetown/resource_aware_exploration/docs/reports/presentations/final_2026-10_src/build_final_presentation.py](file:///home/holetown/resource_aware_exploration/docs/reports/presentations/final_2026-10_src/build_final_presentation.py)
- [/home/holetown/resource_aware_exploration/docs/reports/presentations/final_2026-10_src/build_prof_deck.py](file:///home/holetown/resource_aware_exploration/docs/reports/presentations/final_2026-10_src/build_prof_deck.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/online.py](file:///home/holetown/resource_aware_exploration/ml/exploration/online.py)
- [/home/holetown/resource_aware_exploration/scripts/analyze_drive_test.py](file:///home/holetown/resource_aware_exploration/scripts/analyze_drive_test.py)
- [/home/holetown/resource_aware_exploration/scripts/bootstrap_eval.py](file:///home/holetown/resource_aware_exploration/scripts/bootstrap_eval.py)
- [/home/holetown/resource_aware_exploration/scripts/build_route_dataset.py](file:///home/holetown/resource_aware_exploration/scripts/build_route_dataset.py)
- [/home/holetown/resource_aware_exploration/scripts/check_homography_alignment.py](file:///home/holetown/resource_aware_exploration/scripts/check_homography_alignment.py)
- [/home/holetown/resource_aware_exploration/scripts/compare_evals_common.py](file:///home/holetown/resource_aware_exploration/scripts/compare_evals_common.py)
- [/home/holetown/resource_aware_exploration/scripts/compare_views.py](file:///home/holetown/resource_aware_exploration/scripts/compare_views.py)
- [/home/holetown/resource_aware_exploration/scripts/distance_ablation_report.py](file:///home/holetown/resource_aware_exploration/scripts/distance_ablation_report.py)
- [/home/holetown/resource_aware_exploration/scripts/field/align_drone_robot_clock.py](file:///home/holetown/resource_aware_exploration/scripts/field/align_drone_robot_clock.py)
- [/home/holetown/resource_aware_exploration/scripts/field/annotate_frames.py](file:///home/holetown/resource_aware_exploration/scripts/field/annotate_frames.py)
- [/home/holetown/resource_aware_exploration/scripts/field/annotate_pairs.py](file:///home/holetown/resource_aware_exploration/scripts/field/annotate_pairs.py)
- [/home/holetown/resource_aware_exploration/scripts/field/audit_camera_imu_lag.py](file:///home/holetown/resource_aware_exploration/scripts/field/audit_camera_imu_lag.py)
- [/home/holetown/resource_aware_exploration/scripts/field/audit_sites_driving.py](file:///home/holetown/resource_aware_exploration/scripts/field/audit_sites_driving.py)
- [/home/holetown/resource_aware_exploration/scripts/field/audit_stream_timing.py](file:///home/holetown/resource_aware_exploration/scripts/field/audit_stream_timing.py)
- [/home/holetown/resource_aware_exploration/scripts/field/backbone_comparison.py](file:///home/holetown/resource_aware_exploration/scripts/field/backbone_comparison.py)

## Audit Trail

- EXTRACTED: 1024 (36%)
- INFERRED: 1792 (64%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

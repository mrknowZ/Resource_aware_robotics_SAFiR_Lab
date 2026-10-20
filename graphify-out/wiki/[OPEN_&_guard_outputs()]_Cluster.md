# [OPEN & guard_outputs()] Cluster

> 384 nodes · cohesion 0.01

## Key Concepts

- [OPEN](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L13) (196 connections)
- [guard_outputs()](file:///home/holetown/resource_aware_exploration/scripts/field/output_safety.py#L10) (110 connections)
- [output_safety.py](file:///home/holetown/resource_aware_exploration/scripts/field/output_safety.py#L1) (109 connections)
- [load()](file:///home/holetown/resource_aware_exploration/ml/exploration/online.py#L82) (107 connections)
- [add_overwrite_argument()](file:///home/holetown/resource_aware_exploration/scripts/field/output_safety.py#L21) (78 connections)
- [read_table()](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py#L59) (41 connections)
- [norm()](file:///home/holetown/resource_aware_exploration/scripts/field/check_registration_bev.py#L50) (34 connections)
- [prepare()](file:///home/holetown/resource_aware_exploration/scripts/field/jackal_patch_study.py#L191) (28 connections)
- [consume_overwrite_flag()](file:///home/holetown/resource_aware_exploration/scripts/field/output_safety.py#L25) (24 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/build_trajectory_labels.py#L120) (21 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/compare_front_drone_pixels.py#L83) (17 connections)
- [run()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L142) (17 connections)
- [load_calib()](file:///home/holetown/resource_aware_exploration/scripts/field/front_camera_model.py#L37) (17 connections)
- [jackal_patch_study.py](file:///home/holetown/resource_aware_exploration/scripts/field/jackal_patch_study.py#L1) (16 connections)
- [train()](file:///home/holetown/resource_aware_exploration/scripts/field/jackal_patch_study.py#L335) (16 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/strip_align_front_drone.py#L50) (16 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/check_front_camera_calibration.py#L75) (15 connections)
- [camera_pose()](file:///home/holetown/resource_aware_exploration/scripts/field/front_camera_model.py#L66) (15 connections)
- [collect()](file:///home/holetown/resource_aware_exploration/scripts/bootstrap_eval.py#L44) (14 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_dem.py#L61) (14 connections)
- [grab()](file:///home/holetown/resource_aware_exploration/scripts/media/record_screen.py#L24) (14 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py#L104) (13 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/cut_drone_patches.py#L81) (13 connections)
- [mlp_head()](file:///home/holetown/resource_aware_exploration/scripts/field/dino_whole_frame.py#L172) (13 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/raw_image_dataset.py#L163) (13 connections)
- *... and 359 more nodes in this community*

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
    class Flow {
        +drone_flow_geometry.py()
        +.__init__()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/online.py](file:///home/holetown/resource_aware_exploration/ml/exploration/online.py)
- [/home/holetown/resource_aware_exploration/scripts/bootstrap_eval.py](file:///home/holetown/resource_aware_exploration/scripts/bootstrap_eval.py)
- [/home/holetown/resource_aware_exploration/scripts/compare_evals_common.py](file:///home/holetown/resource_aware_exploration/scripts/compare_evals_common.py)
- [/home/holetown/resource_aware_exploration/scripts/compare_views.py](file:///home/holetown/resource_aware_exploration/scripts/compare_views.py)
- [/home/holetown/resource_aware_exploration/scripts/dataset_stats.py](file:///home/holetown/resource_aware_exploration/scripts/dataset_stats.py)
- [/home/holetown/resource_aware_exploration/scripts/distance_ablation_report.py](file:///home/holetown/resource_aware_exploration/scripts/distance_ablation_report.py)
- [/home/holetown/resource_aware_exploration/scripts/field/align_drone_robot_clock.py](file:///home/holetown/resource_aware_exploration/scripts/field/align_drone_robot_clock.py)
- [/home/holetown/resource_aware_exploration/scripts/field/annotate_frames.py](file:///home/holetown/resource_aware_exploration/scripts/field/annotate_frames.py)
- [/home/holetown/resource_aware_exploration/scripts/field/annotate_pairs.py](file:///home/holetown/resource_aware_exploration/scripts/field/annotate_pairs.py)
- [/home/holetown/resource_aware_exploration/scripts/field/audit_camera_imu_lag.py](file:///home/holetown/resource_aware_exploration/scripts/field/audit_camera_imu_lag.py)
- [/home/holetown/resource_aware_exploration/scripts/field/audit_sites_driving.py](file:///home/holetown/resource_aware_exploration/scripts/field/audit_sites_driving.py)
- [/home/holetown/resource_aware_exploration/scripts/field/audit_stream_timing.py](file:///home/holetown/resource_aware_exploration/scripts/field/audit_stream_timing.py)
- [/home/holetown/resource_aware_exploration/scripts/field/backbone_comparison.py](file:///home/holetown/resource_aware_exploration/scripts/field/backbone_comparison.py)
- [/home/holetown/resource_aware_exploration/scripts/field/battery_mp_paths.py](file:///home/holetown/resource_aware_exploration/scripts/field/battery_mp_paths.py)
- [/home/holetown/resource_aware_exploration/scripts/field/build_drone_patch_dataset.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_drone_patch_dataset.py)
- [/home/holetown/resource_aware_exploration/scripts/field/build_fused_view_dataset.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_fused_view_dataset.py)
- [/home/holetown/resource_aware_exploration/scripts/field/build_lidar_patch_features.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_lidar_patch_features.py)
- [/home/holetown/resource_aware_exploration/scripts/field/build_odom_mosaic.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_odom_mosaic.py)

## Audit Trail

- EXTRACTED: 1116 (44%)
- INFERRED: 1393 (56%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

# [OPEN & load()] Cluster

> 222 nodes · cohesion 0.02

## Key Concepts

- [OPEN](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L13) (168 connections)
- [load()](file:///home/holetown/resource_aware_exploration/scripts/field/audit_sites_driving.py#L41) (88 connections)
- [norm()](file:///home/holetown/resource_aware_exploration/scripts/field/check_registration_bev.py#L42) (32 connections)
- [run()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L134) (17 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/compare_front_drone_pixels.py#L75) (15 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/strip_align_front_drone.py#L42) (14 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_dem.py#L53) (12 connections)
- [register_sessions_lidar.py](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L1) (12 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/real_costmap_routes.py#L40) (12 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L182) (12 connections)
- [solve()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L132) (12 connections)
- [camera_pose()](file:///home/holetown/resource_aware_exploration/scripts/field/front_camera_model.py#L52) (11 connections)
- [load_calib()](file:///home/holetown/resource_aware_exploration/scripts/field/front_camera_model.py#L37) (11 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/refine_registration_paint.py#L38) (11 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/check_registration_bev.py#L47) (10 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/cut_drone_patches.py#L72) (10 connections)
- [drone_flow_geometry.py](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L1) (10 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/verify_robot_track.py#L30) (10 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera.py#L82) (9 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/cut_front_camera_patches.py#L31) (9 connections)
- [selftest()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L107) (9 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/s3_table1_report.py#L39) (9 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/align_drone_robot_clock.py#L63) (8 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/build_fused_view_dataset.py#L20) (8 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/cut_mosaic_patches.py#L55) (8 connections)
- *... and 197 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Flow {
        +drone_flow_geometry.py()
        +.__init__()
    }
    class Session {
        +register_sessions_lidar.py()
        +.__init__()
        +.pose()
        +.structure()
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
- [/home/holetown/resource_aware_exploration/scripts/field/align_drone_robot_clock.py](file:///home/holetown/resource_aware_exploration/scripts/field/align_drone_robot_clock.py)
- [/home/holetown/resource_aware_exploration/scripts/field/annotate_frames.py](file:///home/holetown/resource_aware_exploration/scripts/field/annotate_frames.py)
- [/home/holetown/resource_aware_exploration/scripts/field/audit_sites_driving.py](file:///home/holetown/resource_aware_exploration/scripts/field/audit_sites_driving.py)
- [/home/holetown/resource_aware_exploration/scripts/field/build_front_session_dataset.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_front_session_dataset.py)
- [/home/holetown/resource_aware_exploration/scripts/field/build_fused_view_dataset.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_fused_view_dataset.py)
- [/home/holetown/resource_aware_exploration/scripts/field/build_odom_mosaic.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_odom_mosaic.py)
- [/home/holetown/resource_aware_exploration/scripts/field/build_prior_map_dataset.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_prior_map_dataset.py)
- [/home/holetown/resource_aware_exploration/scripts/field/build_steady_dataset.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_steady_dataset.py)
- [/home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera.py](file:///home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera.py)
- [/home/holetown/resource_aware_exploration/scripts/field/camera_mount_from_depth.py](file:///home/holetown/resource_aware_exploration/scripts/field/camera_mount_from_depth.py)
- [/home/holetown/resource_aware_exploration/scripts/field/check_outdoor_tables.py](file:///home/holetown/resource_aware_exploration/scripts/field/check_outdoor_tables.py)
- [/home/holetown/resource_aware_exploration/scripts/field/check_registration_bev.py](file:///home/holetown/resource_aware_exploration/scripts/field/check_registration_bev.py)
- [/home/holetown/resource_aware_exploration/scripts/field/compare_front_drone_pixels.py](file:///home/holetown/resource_aware_exploration/scripts/field/compare_front_drone_pixels.py)
- [/home/holetown/resource_aware_exploration/scripts/field/compare_real_sim_labels.py](file:///home/holetown/resource_aware_exploration/scripts/field/compare_real_sim_labels.py)
- [/home/holetown/resource_aware_exploration/scripts/field/cut_drone_patches.py](file:///home/holetown/resource_aware_exploration/scripts/field/cut_drone_patches.py)
- [/home/holetown/resource_aware_exploration/scripts/field/cut_front_camera_patches.py](file:///home/holetown/resource_aware_exploration/scripts/field/cut_front_camera_patches.py)
- [/home/holetown/resource_aware_exploration/scripts/field/cut_mosaic_patches.py](file:///home/holetown/resource_aware_exploration/scripts/field/cut_mosaic_patches.py)
- [/home/holetown/resource_aware_exploration/scripts/field/decode_velodyne_scans.py](file:///home/holetown/resource_aware_exploration/scripts/field/decode_velodyne_scans.py)

## Audit Trail

- EXTRACTED: 523 (45%)
- INFERRED: 638 (55%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

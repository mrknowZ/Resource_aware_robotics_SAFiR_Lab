# [OPEN & write()] Cluster

> 117 nodes · cohesion 0.03

## Key Concepts

- [OPEN](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L13) (110 connections)
- [write()](file:///home/holetown/resource_aware_exploration/scripts/pair_view_datasets.py#L25) (34 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/build_trajectory_labels.py#L104) (14 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/autonomous_avoid_capture.py#L79) (11 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py#L96) (11 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/verify_robot_track.py#L30) (9 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/cut_drone_patches.py#L72) (8 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/record_manual_drive_capture.py#L46) (8 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/imu_logger.py#L47) (7 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/lidar_logger.py#L42) (7 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/verify_label_windows.py#L35) (7 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/wheel_energy_logger.py#L26) (7 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/build_odom_mosaic.py#L31) (6 connections)
- [load_passes()](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py#L74) (6 connections)
- [Lidar](file:///home/holetown/resource_aware_exploration/scripts/field/build_trajectory_labels.py#L68) (6 connections)
- [build_outdoor_patch_labels.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py#L1) (6 connections)
- [coexistence_probe.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py#L1) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/pc_contact_sheet.py#L48) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/record_human_drive.py#L40) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/tt_strip_stats.py#L39) (6 connections)
- [find_table()](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py#L66) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py#L141) (5 connections)
- [_write_ppm()](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py#L115) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/compare_real_sim_labels.py#L26) (5 connections)
- [boot_diff()](file:///home/holetown/resource_aware_exploration/scripts/field/compare_sessions.py#L34) (5 connections)
- *... and 92 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Lidar {
        +build_trajectory_labels.py()
        +.__init__()
        +.scan()
        +.unit()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js)
- [/home/holetown/resource_aware_exploration/scripts/autonomous_avoid_capture.py](file:///home/holetown/resource_aware_exploration/scripts/autonomous_avoid_capture.py)
- [/home/holetown/resource_aware_exploration/scripts/capture_recorder.py](file:///home/holetown/resource_aware_exploration/scripts/capture_recorder.py)
- [/home/holetown/resource_aware_exploration/scripts/field/build_odom_mosaic.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_odom_mosaic.py)
- [/home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py)
- [/home/holetown/resource_aware_exploration/scripts/field/build_trajectory_labels.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_trajectory_labels.py)
- [/home/holetown/resource_aware_exploration/scripts/field/check_outdoor_tables.py](file:///home/holetown/resource_aware_exploration/scripts/field/check_outdoor_tables.py)
- [/home/holetown/resource_aware_exploration/scripts/field/compare_real_sim_labels.py](file:///home/holetown/resource_aware_exploration/scripts/field/compare_real_sim_labels.py)
- [/home/holetown/resource_aware_exploration/scripts/field/compare_sessions.py](file:///home/holetown/resource_aware_exploration/scripts/field/compare_sessions.py)
- [/home/holetown/resource_aware_exploration/scripts/field/cut_drone_patches.py](file:///home/holetown/resource_aware_exploration/scripts/field/cut_drone_patches.py)
- [/home/holetown/resource_aware_exploration/scripts/field/drone_lane.py](file:///home/holetown/resource_aware_exploration/scripts/field/drone_lane.py)
- [/home/holetown/resource_aware_exploration/scripts/field/make_block_folds.py](file:///home/holetown/resource_aware_exploration/scripts/field/make_block_folds.py)
- [/home/holetown/resource_aware_exploration/scripts/field/make_verification_exclusions.py](file:///home/holetown/resource_aware_exploration/scripts/field/make_verification_exclusions.py)
- [/home/holetown/resource_aware_exploration/scripts/field/verify_label_windows.py](file:///home/holetown/resource_aware_exploration/scripts/field/verify_label_windows.py)
- [/home/holetown/resource_aware_exploration/scripts/field/verify_robot_track.py](file:///home/holetown/resource_aware_exploration/scripts/field/verify_robot_track.py)
- [/home/holetown/resource_aware_exploration/scripts/front_camera_logger.py](file:///home/holetown/resource_aware_exploration/scripts/front_camera_logger.py)
- [/home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/diagnose_and_set_spawn.py](file:///home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/diagnose_and_set_spawn.py)
- [/home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/monitor_spawn_agent.py](file:///home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/monitor_spawn_agent.py)
- [/home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/step_by_step_solve.py](file:///home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/step_by_step_solve.py)
- [/home/holetown/resource_aware_exploration/scripts/imu_logger.py](file:///home/holetown/resource_aware_exploration/scripts/imu_logger.py)

## Audit Trail

- EXTRACTED: 256 (48%)
- INFERRED: 281 (52%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

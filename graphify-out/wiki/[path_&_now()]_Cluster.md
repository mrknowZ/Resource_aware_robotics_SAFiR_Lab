# [path & now()] Cluster

> 164 nodes · cohesion 0.02

## Key Concepts

- [path](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L3) (138 connections)
- [drone_lane.py](file:///home/holetown/resource_aware_exploration/scripts/field/drone_lane.py#L1) (30 connections)
- [now()](file:///home/holetown/resource_aware_exploration/scripts/field/process_drone_video.py#L41) (30 connections)
- [test_drone_lane.py](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_drone_lane.py#L1) (25 connections)
- [read_table()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_lane.py#L457) (19 connections)
- [cmd_patches()](file:///home/holetown/resource_aware_exploration/scripts/field/process_drone_video.py#L222) (16 connections)
- [cmd_track()](file:///home/holetown/resource_aware_exploration/scripts/field/process_drone_video.py#L70) (16 connections)
- [register_frame()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_lane.py#L160) (15 connections)
- [cmd_speed()](file:///home/holetown/resource_aware_exploration/scripts/field/process_drone_video.py#L190) (15 connections)
- [cmd_sync()](file:///home/holetown/resource_aware_exploration/scripts/field/process_drone_video.py#L138) (15 connections)
- [make_fixture()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_fixture.py#L127) (14 connections)
- [process_drone_video.py](file:///home/holetown/resource_aware_exploration/scripts/field/process_drone_video.py#L1) (13 connections)
- [apply_h()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_lane.py#L68) (12 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/real_costmap_routes.py#L40) (12 connections)
- [test_tilted_gimbal_bias_is_small_but_present()](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_drone_lane.py#L264) (11 connections)
- [load_layout()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_lane.py#L56) (10 connections)
- [write_json()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L32) (10 connections)
- [test_registration_rotated_drone()](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_drone_lane.py#L155) (10 connections)
- [detect_blobs()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_lane.py#L117) (9 connections)
- [fit_homography()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_lane.py#L89) (9 connections)
- [write_csv()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py#L525) (9 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/verify_robot_track.py#L30) (9 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/align_drone_robot_clock.py#L63) (8 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/cut_drone_patches.py#L72) (8 connections)
- [NadirCamera](file:///home/holetown/resource_aware_exploration/scripts/field/drone_fixture.py#L21) (8 connections)
- *... and 139 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class NadirCamera {
        +drone_fixture.py()
        +.__init__()
        +.project()
        +.H_lane_to_px()
    }
    class HerculesTwistToCarCmd {
        +hercules_twist_to_car_cmd.py()
        +.__init__()
        +.cmd_vel_callback()
        +.timer_callback()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_twist_to_car_cmd.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_twist_to_car_cmd.py)
- [/home/holetown/resource_aware_exploration/scripts/ask_local.py](file:///home/holetown/resource_aware_exploration/scripts/ask_local.py)
- [/home/holetown/resource_aware_exploration/scripts/expand_views.py](file:///home/holetown/resource_aware_exploration/scripts/expand_views.py)
- [/home/holetown/resource_aware_exploration/scripts/field/align_drone_robot_clock.py](file:///home/holetown/resource_aware_exploration/scripts/field/align_drone_robot_clock.py)
- [/home/holetown/resource_aware_exploration/scripts/field/build_odom_mosaic.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_odom_mosaic.py)
- [/home/holetown/resource_aware_exploration/scripts/field/cut_drone_patches.py](file:///home/holetown/resource_aware_exploration/scripts/field/cut_drone_patches.py)
- [/home/holetown/resource_aware_exploration/scripts/field/drone_fixture.py](file:///home/holetown/resource_aware_exploration/scripts/field/drone_fixture.py)
- [/home/holetown/resource_aware_exploration/scripts/field/drone_lane.py](file:///home/holetown/resource_aware_exploration/scripts/field/drone_lane.py)
- [/home/holetown/resource_aware_exploration/scripts/field/process_drone_video.py](file:///home/holetown/resource_aware_exploration/scripts/field/process_drone_video.py)
- [/home/holetown/resource_aware_exploration/scripts/field/real_costmap_routes.py](file:///home/holetown/resource_aware_exploration/scripts/field/real_costmap_routes.py)
- [/home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py)
- [/home/holetown/resource_aware_exploration/scripts/field/tests/test_drone_lane.py](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_drone_lane.py)
- [/home/holetown/resource_aware_exploration/scripts/field/verify_robot_track.py](file:///home/holetown/resource_aware_exploration/scripts/field/verify_robot_track.py)
- [/home/holetown/resource_aware_exploration/scripts/overlay_labels_on_frames.py](file:///home/holetown/resource_aware_exploration/scripts/overlay_labels_on_frames.py)
- [/home/holetown/resource_aware_exploration/scripts/record_manual_drive_capture.py](file:///home/holetown/resource_aware_exploration/scripts/record_manual_drive_capture.py)
- [/home/holetown/resource_aware_exploration/scripts/run_corridor_session.py](file:///home/holetown/resource_aware_exploration/scripts/run_corridor_session.py)
- [/home/holetown/resource_aware_exploration/scripts/setup_forest_environment.py](file:///home/holetown/resource_aware_exploration/scripts/setup_forest_environment.py)
- [/home/holetown/resource_aware_exploration/scripts/split_capture_clean_segments.py](file:///home/holetown/resource_aware_exploration/scripts/split_capture_clean_segments.py)

## Audit Trail

- EXTRACTED: 415 (48%)
- INFERRED: 443 (52%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

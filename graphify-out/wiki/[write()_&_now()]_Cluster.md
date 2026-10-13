# [write() & now()] Cluster

> 127 nodes · cohesion 0.03

## Key Concepts

- [drone_lane.py](file:///home/holetown/resource_aware_exploration/scripts/field/drone_lane.py#L1) (30 connections)
- [write()](file:///home/holetown/resource_aware_exploration/scripts/pair_view_datasets.py#L25) (28 connections)
- [now()](file:///home/holetown/resource_aware_exploration/scripts/field/process_drone_video.py#L41) (27 connections)
- [test_drone_lane.py](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_drone_lane.py#L1) (25 connections)
- [.index()](file:///home/holetown/resource_aware_exploration/ml/trajectory/geometry.py#L82) (18 connections)
- [cmd_patches()](file:///home/holetown/resource_aware_exploration/scripts/field/process_drone_video.py#L222) (16 connections)
- [cmd_track()](file:///home/holetown/resource_aware_exploration/scripts/field/process_drone_video.py#L70) (16 connections)
- [register_frame()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_lane.py#L160) (15 connections)
- [cmd_speed()](file:///home/holetown/resource_aware_exploration/scripts/field/process_drone_video.py#L190) (15 connections)
- [cmd_sync()](file:///home/holetown/resource_aware_exploration/scripts/field/process_drone_video.py#L138) (15 connections)
- [make_fixture()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_fixture.py#L127) (13 connections)
- [process_drone_video.py](file:///home/holetown/resource_aware_exploration/scripts/field/process_drone_video.py#L1) (13 connections)
- [apply_h()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_lane.py#L68) (12 connections)
- [write_json()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L32) (11 connections)
- [test_tilted_gimbal_bias_is_small_but_present()](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_drone_lane.py#L264) (11 connections)
- [load_layout()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_lane.py#L56) (10 connections)
- [test_registration_rotated_drone()](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_drone_lane.py#L155) (10 connections)
- [detect_blobs()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_lane.py#L117) (9 connections)
- [fit_homography()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_lane.py#L89) (9 connections)
- [write_csv()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py#L525) (9 connections)
- [NadirCamera](file:///home/holetown/resource_aware_exploration/scripts/field/drone_fixture.py#L21) (8 connections)
- [render_frame()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_fixture.py#L84) (8 connections)
- [drone_fixture.py](file:///home/holetown/resource_aware_exploration/scripts/field/drone_fixture.py#L1) (7 connections)
- [still_detections()](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_drone_lane.py#L65) (7 connections)
- [test_registration_without_key_marker_is_ambiguous_unless_prior()](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_drone_lane.py#L137) (7 connections)
- *... and 102 more nodes in this community*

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

- [/home/holetown/resource_aware_exploration/docs/reports/presentations/make_io_architecture.py](file:///home/holetown/resource_aware_exploration/docs/reports/presentations/make_io_architecture.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py)
- [/home/holetown/resource_aware_exploration/ml/trajectory/geometry.py](file:///home/holetown/resource_aware_exploration/ml/trajectory/geometry.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_twist_to_car_cmd.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_twist_to_car_cmd.py)
- [/home/holetown/resource_aware_exploration/scripts/field/drone_fixture.py](file:///home/holetown/resource_aware_exploration/scripts/field/drone_fixture.py)
- [/home/holetown/resource_aware_exploration/scripts/field/drone_lane.py](file:///home/holetown/resource_aware_exploration/scripts/field/drone_lane.py)
- [/home/holetown/resource_aware_exploration/scripts/field/process_drone_video.py](file:///home/holetown/resource_aware_exploration/scripts/field/process_drone_video.py)
- [/home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py)
- [/home/holetown/resource_aware_exploration/scripts/field/session_readings.py](file:///home/holetown/resource_aware_exploration/scripts/field/session_readings.py)
- [/home/holetown/resource_aware_exploration/scripts/field/tests/test_drone_lane.py](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_drone_lane.py)
- [/home/holetown/resource_aware_exploration/scripts/pair_view_datasets.py](file:///home/holetown/resource_aware_exploration/scripts/pair_view_datasets.py)

## Audit Trail

- EXTRACTED: 347 (56%)
- INFERRED: 268 (44%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

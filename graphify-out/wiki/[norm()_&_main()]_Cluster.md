# [norm() & main()] Cluster

> 96 nodes · cohesion 0.04

## Key Concepts

- [norm()](file:///home/holetown/resource_aware_exploration/scripts/field/check_registration_bev.py#L50) (32 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/drive_straight_capture.py#L139) (24 connections)
- [run()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L142) (17 connections)
- [PathFollower](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L13) (15 connections)
- [drone_flow_geometry.py](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L1) (11 connections)
- [gimbal_relative()](file:///home/holetown/resource_aware_exploration/scripts/gimbal.py#L60) (10 connections)
- [selftest()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L115) (9 connections)
- [qmul()](file:///home/holetown/resource_aware_exploration/scripts/gimbal.py#L22) (9 connections)
- [gimbal.py](file:///home/holetown/resource_aware_exploration/scripts/gimbal.py#L1) (9 connections)
- [test_drive_control.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py#L1) (8 connections)
- [speed_command()](file:///home/holetown/resource_aware_exploration/scripts/drive_control.py#L34) (7 connections)
- [optical_axis_tilt_deg()](file:///home/holetown/resource_aware_exploration/scripts/gimbal.py#L68) (7 connections)
- [q_axis()](file:///home/holetown/resource_aware_exploration/scripts/gimbal.py#L36) (7 connections)
- [body()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_gimbal.py#L12) (7 connections)
- [rotate()](file:///home/holetown/resource_aware_exploration/scripts/gimbal.py#L49) (6 connections)
- [drive_straight_capture.py](file:///home/holetown/resource_aware_exploration/scripts/drive_straight_capture.py#L1) (6 connections)
- [test_path_follow.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py#L1) (6 connections)
- [coexistence_probe.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py#L1) (6 connections)
- [.initial_heading()](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L51) (6 connections)
- [test_gimbal_cancels_roll_and_pitch_and_keeps_yaw()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_gimbal.py#L24) (6 connections)
- [drive()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py#L10) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py#L141) (5 connections)
- [_write_ppm()](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py#L115) (5 connections)
- [gate_reported_speed()](file:///home/holetown/resource_aware_exploration/scripts/drive_control.py#L55) (5 connections)
- [wheel_energy_build_info()](file:///home/holetown/resource_aware_exploration/scripts/drive_straight_capture.py#L74) (5 connections)
- *... and 71 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Flow {
        +drone_flow_geometry.py()
        +.__init__()
    }
    class PathFollower {
        +path_follow.py()
        +.__init__()
        +._project()
        +.point_at()
        +.initial_heading()
        +.update()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/scripts/drive_control.py](file:///home/holetown/resource_aware_exploration/scripts/drive_control.py)
- [/home/holetown/resource_aware_exploration/scripts/drive_straight_capture.py](file:///home/holetown/resource_aware_exploration/scripts/drive_straight_capture.py)
- [/home/holetown/resource_aware_exploration/scripts/field/check_registration_bev.py](file:///home/holetown/resource_aware_exploration/scripts/field/check_registration_bev.py)
- [/home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py)
- [/home/holetown/resource_aware_exploration/scripts/gimbal.py](file:///home/holetown/resource_aware_exploration/scripts/gimbal.py)
- [/home/holetown/resource_aware_exploration/scripts/path_follow.py](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_gimbal.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_gimbal.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py)
- [/home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py)

## Audit Trail

- EXTRACTED: 263 (66%)
- INFERRED: 138 (34%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

# [main() & PathFollower] Cluster

> 73 nodes · cohesion 0.05

## Key Concepts

- [main()](file:///home/holetown/resource_aware_exploration/scripts/drive_straight_capture.py#L131) (23 connections)
- [PathFollower](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L13) (15 connections)
- [gimbal_relative()](file:///home/holetown/resource_aware_exploration/scripts/gimbal.py#L60) (10 connections)
- [qmul()](file:///home/holetown/resource_aware_exploration/scripts/gimbal.py#L22) (9 connections)
- [gimbal.py](file:///home/holetown/resource_aware_exploration/scripts/gimbal.py#L1) (9 connections)
- [test_drive_control.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py#L1) (8 connections)
- [speed_command()](file:///home/holetown/resource_aware_exploration/scripts/drive_control.py#L34) (7 connections)
- [optical_axis_tilt_deg()](file:///home/holetown/resource_aware_exploration/scripts/gimbal.py#L68) (7 connections)
- [q_axis()](file:///home/holetown/resource_aware_exploration/scripts/gimbal.py#L36) (7 connections)
- [body()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_gimbal.py#L12) (7 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/wheel_energy_logger.py#L26) (7 connections)
- [rotate()](file:///home/holetown/resource_aware_exploration/scripts/gimbal.py#L49) (6 connections)
- [test_path_follow.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py#L1) (6 connections)
- [.initial_heading()](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L51) (6 connections)
- [test_gimbal_cancels_roll_and_pitch_and_keeps_yaw()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_gimbal.py#L24) (6 connections)
- [drive()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py#L10) (6 connections)
- [gate_reported_speed()](file:///home/holetown/resource_aware_exploration/scripts/drive_control.py#L55) (5 connections)
- [wheel_energy_build_info()](file:///home/holetown/resource_aware_exploration/scripts/drive_straight_capture.py#L66) (5 connections)
- [wheel_energy_line()](file:///home/holetown/resource_aware_exploration/scripts/drive_straight_capture.py#L86) (5 connections)
- [nadir_world()](file:///home/holetown/resource_aware_exploration/scripts/gimbal.py#L55) (5 connections)
- [drive_straight_capture.py](file:///home/holetown/resource_aware_exploration/scripts/drive_straight_capture.py#L1) (5 connections)
- [test_gimbal.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_gimbal.py#L1) (5 connections)
- [.point_at()](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L40) (5 connections)
- [test_body_fixed_mount_is_nadir_only_when_level()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_gimbal.py#L18) (5 connections)
- [gate_speed_floor()](file:///home/holetown/resource_aware_exploration/scripts/drive_control.py#L50) (4 connections)
- *... and 48 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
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
- [/home/holetown/resource_aware_exploration/scripts/gimbal.py](file:///home/holetown/resource_aware_exploration/scripts/gimbal.py)
- [/home/holetown/resource_aware_exploration/scripts/path_follow.py](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_gimbal.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_gimbal.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py)
- [/home/holetown/resource_aware_exploration/scripts/wheel_energy_logger.py](file:///home/holetown/resource_aware_exploration/scripts/wheel_energy_logger.py)

## Audit Trail

- EXTRACTED: 178 (65%)
- INFERRED: 96 (35%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

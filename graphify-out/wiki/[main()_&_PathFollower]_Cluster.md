# [main() & PathFollower] Cluster

> 77 nodes · cohesion 0.04

## Key Concepts

- [main()](file:///home/holetown/resource_aware_exploration/scripts/drive_straight_capture.py#L139) (24 connections)
- [PathFollower](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L13) (23 connections)
- [test_drive_control.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py#L1) (11 connections)
- [gimbal_relative()](file:///home/holetown/resource_aware_exploration/scripts/gimbal.py#L60) (10 connections)
- [qmul()](file:///home/holetown/resource_aware_exploration/scripts/gimbal.py#L22) (9 connections)
- [gimbal.py](file:///home/holetown/resource_aware_exploration/scripts/gimbal.py#L1) (9 connections)
- [speed_command()](file:///home/holetown/resource_aware_exploration/scripts/drive_control.py#L38) (8 connections)
- [optical_axis_tilt_deg()](file:///home/holetown/resource_aware_exploration/scripts/gimbal.py#L68) (7 connections)
- [q_axis()](file:///home/holetown/resource_aware_exploration/scripts/gimbal.py#L36) (7 connections)
- [.initial_heading()](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L51) (7 connections)
- [check_run()](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py#L394) (7 connections)
- [body()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_gimbal.py#L12) (7 connections)
- [drive_straight_capture.py](file:///home/holetown/resource_aware_exploration/scripts/drive_straight_capture.py#L1) (6 connections)
- [test_path_follow.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py#L1) (6 connections)
- [test_gimbal_cancels_roll_and_pitch_and_keeps_yaw()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_gimbal.py#L24) (6 connections)
- [drive()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py#L10) (6 connections)
- [gate_reported_speed()](file:///home/holetown/resource_aware_exploration/scripts/drive_control.py#L80) (5 connections)
- [speed_command_smooth()](file:///home/holetown/resource_aware_exploration/scripts/drive_control.py#L55) (5 connections)
- [wait_ready()](file:///home/holetown/resource_aware_exploration/scripts/drive_straight_capture.py#L113) (5 connections)
- [wheel_energy_build_info()](file:///home/holetown/resource_aware_exploration/scripts/drive_straight_capture.py#L74) (5 connections)
- [wheel_energy_line()](file:///home/holetown/resource_aware_exploration/scripts/drive_straight_capture.py#L94) (5 connections)
- [nadir_world()](file:///home/holetown/resource_aware_exploration/scripts/gimbal.py#L55) (5 connections)
- [rotate()](file:///home/holetown/resource_aware_exploration/scripts/gimbal.py#L49) (5 connections)
- [drive_control.py](file:///home/holetown/resource_aware_exploration/scripts/drive_control.py#L1) (5 connections)
- [test_gimbal.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_gimbal.py#L1) (5 connections)
- *... and 52 more nodes in this community*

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
- [/home/holetown/resource_aware_exploration/scripts/run_route_session.py](file:///home/holetown/resource_aware_exploration/scripts/run_route_session.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_gimbal.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_gimbal.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py)

## Audit Trail

- EXTRACTED: 189 (63%)
- INFERRED: 112 (37%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

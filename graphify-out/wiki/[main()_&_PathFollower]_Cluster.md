# [main() & PathFollower] Cluster

> 35 nodes · cohesion 0.09

## Key Concepts

- [main()](file:///home/holetown/resource_aware_exploration/scripts/drive_straight_capture.py#L59) (12 connections)
- [PathFollower](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L13) (11 connections)
- [speed_command()](file:///home/holetown/resource_aware_exploration/scripts/drive_control.py#L24) (6 connections)
- [test_drive_control.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py#L1) (6 connections)
- [test_path_follow.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py#L1) (6 connections)
- [.initial_heading()](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L51) (6 connections)
- [drive()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py#L10) (6 connections)
- [.point_at()](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L40) (5 connections)
- [lane_reference()](file:///home/holetown/resource_aware_exploration/scripts/drive_control.py#L40) (4 connections)
- [.update()](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L56) (4 connections)
- [._project()](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L27) (3 connections)
- [old_controller()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py#L11) (3 connections)
- [test_brake_off_reproduces_the_old_controller_exactly()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py#L20) (3 connections)
- [test_initial_heading_and_bad_input()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py#L42) (3 connections)
- [yaw_of()](file:///home/holetown/resource_aware_exploration/scripts/drive_straight_capture.py#L54) (2 connections)
- [drive_control.py](file:///home/holetown/resource_aware_exploration/scripts/drive_control.py#L1) (2 connections)
- [drive_straight_capture.py](file:///home/holetown/resource_aware_exploration/scripts/drive_straight_capture.py#L1) (2 connections)
- [path_follow.py](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L1) (2 connections)
- [.__init__()](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L14) (2 connections)
- [test_brake_mode_never_sends_exactly_zero_throttle()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py#L38) (2 connections)
- [test_brake_mode_sends_negative_throttle_above_the_deadband_and_freezes_the_integral()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py#L29) (2 connections)
- [test_lane_reference_projection_and_sign()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py#L46) (2 connections)
- [Offline tests of scripts/path_follow.py: a unicycle model (0.9 m/s, steering = k](file:///home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py#L1) (2 connections)
- [test_l_shaped_path()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py#L32) (2 connections)
- [test_straight_converges_from_offset()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py#L27) (2 connections)
- *... and 10 more nodes in this community*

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
- [/home/holetown/resource_aware_exploration/scripts/path_follow.py](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py)

## Audit Trail

- EXTRACTED: 76 (68%)
- INFERRED: 35 (32%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

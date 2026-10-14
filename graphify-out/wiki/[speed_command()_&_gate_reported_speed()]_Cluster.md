# [speed_command() & gate_reported_speed()] Cluster

> 19 nodes · cohesion 0.15

## Key Concepts

- [test_drive_control.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py#L1) (8 connections)
- [speed_command()](file:///home/holetown/resource_aware_exploration/scripts/drive_control.py#L34) (7 connections)
- [gate_reported_speed()](file:///home/holetown/resource_aware_exploration/scripts/drive_control.py#L55) (5 connections)
- [gate_speed_floor()](file:///home/holetown/resource_aware_exploration/scripts/drive_control.py#L50) (4 connections)
- [lane_reference()](file:///home/holetown/resource_aware_exploration/scripts/drive_control.py#L65) (4 connections)
- [drive_control.py](file:///home/holetown/resource_aware_exploration/scripts/drive_control.py#L1) (4 connections)
- [old_controller()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py#L11) (3 connections)
- [test_brake_off_reproduces_the_old_controller_exactly()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py#L20) (3 connections)
- [test_gate_reported_speed_floor_scales_with_the_target()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py#L62) (3 connections)
- [test_brake_mode_never_sends_exactly_zero_throttle()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py#L38) (2 connections)
- [test_brake_mode_sends_negative_throttle_above_the_deadband_and_freezes_the_integral()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py#L29) (2 connections)
- [test_floor_without_brake_never_sends_zero_and_never_brakes()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py#L53) (2 connections)
- [test_lane_reference_projection_and_sign()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py#L46) (2 connections)
- [Return (throttle to send, effective brake, integ) for target speed v_ref and mea](file:///home/holetown/resource_aware_exploration/scripts/drive_control.py#L36) (1 connections)
- [Printed speeds at or below this are start-up/stop samples and are left out of th](file:///home/holetown/resource_aware_exploration/scripts/drive_control.py#L51) (1 connections)
- [Median of the printed speeds above gate_speed_floor(target_speed); None if there](file:///home/holetown/resource_aware_exploration/scripts/drive_control.py#L56) (1 connections)
- [Projection of (x, y) on the line through (x0, y0) along heading (rad, NED yaw):](file:///home/holetown/resource_aware_exploration/scripts/drive_control.py#L66) (1 connections)
- [Tests for scripts/drive_control.py (pure control helpers of drive_straight_captu](file:///home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py#L1) (1 connections)
- [The inline controller of drive_straight_capture.py before 2026-10-01 (lines 268-](file:///home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py#L12) (1 connections)

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/scripts/drive_control.py](file:///home/holetown/resource_aware_exploration/scripts/drive_control.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py)

## Audit Trail

- EXTRACTED: 38 (69%)
- INFERRED: 17 (31%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

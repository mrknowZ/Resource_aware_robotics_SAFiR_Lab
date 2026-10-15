# [speed_command() & gate_reported_speed()] Cluster

> 24 nodes · cohesion 0.12

## Key Concepts

- [test_drive_control.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py#L1) (11 connections)
- [speed_command()](file:///home/holetown/resource_aware_exploration/scripts/drive_control.py#L38) (8 connections)
- [gate_reported_speed()](file:///home/holetown/resource_aware_exploration/scripts/drive_control.py#L80) (5 connections)
- [speed_command_smooth()](file:///home/holetown/resource_aware_exploration/scripts/drive_control.py#L55) (5 connections)
- [drive_control.py](file:///home/holetown/resource_aware_exploration/scripts/drive_control.py#L1) (5 connections)
- [gate_speed_floor()](file:///home/holetown/resource_aware_exploration/scripts/drive_control.py#L75) (4 connections)
- [lane_reference()](file:///home/holetown/resource_aware_exploration/scripts/drive_control.py#L90) (4 connections)
- [old_controller()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py#L13) (3 connections)
- [test_brake_off_reproduces_the_old_controller_exactly()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py#L22) (3 connections)
- [test_gate_reported_speed_floor_scales_with_the_target()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py#L64) (3 connections)
- [test_api_brake_keeps_throttle_floor_and_sends_positive_brake()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py#L73) (2 connections)
- [test_brake_mode_never_sends_exactly_zero_throttle()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py#L40) (2 connections)
- [test_brake_mode_sends_negative_throttle_above_the_deadband_and_freezes_the_integral()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py#L31) (2 connections)
- [test_floor_without_brake_never_sends_zero_and_never_brakes()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py#L55) (2 connections)
- [test_lane_reference_projection_and_sign()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py#L48) (2 connections)
- [test_smooth_brake_has_no_chatter_on_a_simulated_frictionless_cart()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py#L87) (2 connections)
- [test_smooth_outputs_bounded()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py#L103) (2 connections)
- [Return (throttle to send, brake, integ) for target speed v_ref and measured spee](file:///home/holetown/resource_aware_exploration/scripts/drive_control.py#L40) (1 connections)
- [Chatter-free speed control for the api-brake plugin (2026-10-15). One signed com](file:///home/holetown/resource_aware_exploration/scripts/drive_control.py#L57) (1 connections)
- [Printed speeds at or below this are start-up/stop samples and are left out of th](file:///home/holetown/resource_aware_exploration/scripts/drive_control.py#L76) (1 connections)
- [Median of the printed speeds above gate_speed_floor(target_speed); None if there](file:///home/holetown/resource_aware_exploration/scripts/drive_control.py#L81) (1 connections)
- [Projection of (x, y) on the line through (x0, y0) along heading (rad, NED yaw):](file:///home/holetown/resource_aware_exploration/scripts/drive_control.py#L91) (1 connections)
- [Tests for scripts/drive_control.py (pure control helpers of drive_straight_captu](file:///home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py#L1) (1 connections)
- [The inline controller of drive_straight_capture.py before 2026-10-01 (lines 268-](file:///home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py#L14) (1 connections)

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/scripts/drive_control.py](file:///home/holetown/resource_aware_exploration/scripts/drive_control.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_drive_control.py)

## Audit Trail

- EXTRACTED: 48 (67%)
- INFERRED: 24 (33%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

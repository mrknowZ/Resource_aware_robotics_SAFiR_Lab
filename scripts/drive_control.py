#!/usr/bin/env python3
"""Pure control helpers for drive_straight_capture.py (simulation drives): the speed command and the lane reference.

speed_command: PI + feed-forward throttle on measured speed, the drive's controller since 2026-09-24 (anti-windup clamp
+-0.5/ki on the integral). brake_kp = 0 (the default) reproduces that controller exactly: throttle in [0, max_throttle],
never braking. On 2026-10-01 it overspeeded downhill on smooth ground (1.10-1.25x on ~1.5 deg,
results/20261001_outcome_labels_existing/) because a small positive throttle keeps the drive engaged.
brake_kp > 0 (brake mode), written for the HERCULES skid-steer Husky, whose API ignores the brake field and turns a
NEGATIVE throttle into brake input (SkidVehiclePawnApi.cpp updateMovement), while a throttle of exactly 0 acts as a hard
stop (2-4 m/s2, measured; results/20261001_step2_brake_logging/): when the measured speed exceeds the target by more
than brake_deadband, the returned throttle is -min(max_brake, brake_kp * excess) and the integral is frozen; otherwise
the PI throttle is floored at min_throttle so that exactly 0 is never sent.

lane_reference: the reference point of a heading-hold drive, i.e. the projection of the vehicle position on the straight
line from the start along the held heading, and the signed cross-track distance (NED: + = right of the heading).

Plain math, no simulator imports; tests in scripts/tests/test_drive_control.py.
"""
import math

FEEDFORWARD = 0.35


def speed_command(v_ref, v, integ, dt, kp=0.55, ki=0.0, max_throttle=0.85, brake_kp=0.0, brake_deadband=0.05,
                  max_brake=1.0, feedforward=FEEDFORWARD, min_throttle=0.02):
    """Return (throttle to send, effective brake, integ) for target speed v_ref and measured speed v (m/s).

    Brake mode (brake_kp > 0) sends braking as a negative throttle; the effective brake is then -throttle."""
    excess = v - v_ref - brake_deadband
    if brake_kp > 0 and excess > 0:
        b = min(max_brake, brake_kp * excess)
        return -b, b, integ
    e = v_ref - v
    if ki > 0:
        integ = max(-0.5 / ki, min(0.5 / ki, integ + e * dt))
    low = min_throttle if brake_kp > 0 else 0.0
    return max(low, min(max_throttle, kp * e + ki * integ + feedforward)), 0.0, integ


def lane_reference(x, y, x0, y0, heading):
    """Projection of (x, y) on the line through (x0, y0) along heading (rad, NED yaw): (ref_x, ref_y, cross_track)."""
    c, s = math.cos(heading), math.sin(heading)
    along = (x - x0) * c + (y - y0) * s
    return x0 + along * c, y0 + along * s, -(x - x0) * s + (y - y0) * c

"""Tests for scripts/drive_control.py (pure control helpers of drive_straight_capture.py)."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import drive_control as dc  # noqa: E402


def old_controller(v_ref, v, integ, dt, kp, ki, max_throttle):
    """The inline controller of drive_straight_capture.py before 2026-10-01 (lines 268-275), copied verbatim."""
    e_v = v_ref - v
    if ki > 0:
        integ = max(-0.5 / ki, min(0.5 / ki, integ + e_v * dt))
    throttle = max(0.0, min(max_throttle, kp * e_v + ki * integ + 0.35))
    return throttle, 0.0, integ


def test_brake_off_reproduces_the_old_controller_exactly():
    rng = random.Random(0)
    for _ in range(5000):
        args = (rng.uniform(0.3, 1.5), rng.uniform(0.0, 2.0), rng.uniform(-3, 3), rng.choice([0.05, 0.1]),
                rng.uniform(0.2, 1.0), rng.choice([0.0, 0.3, 0.5]), rng.uniform(0.6, 1.0))
        v_ref, v, integ, dt, kp, ki, mt = args
        assert dc.speed_command(v_ref, v, integ, dt, kp=kp, ki=ki, max_throttle=mt) == old_controller(*args)


def test_brake_mode_sends_negative_throttle_above_the_deadband_and_freezes_the_integral():
    thr, brk, integ = dc.speed_command(0.9, 0.94, 1.0, 0.05, ki=0.3, brake_kp=2.0, brake_deadband=0.05)
    assert brk == 0.0 and thr > 0.0                      # 0.04 m/s over: inside the deadband, PI as before
    thr, brk, integ = dc.speed_command(0.9, 1.15, 1.0, 0.05, ki=0.3, brake_kp=2.0, brake_deadband=0.05)
    assert math.isclose(thr, -0.4) and math.isclose(brk, 0.4) and integ == 1.0   # HERCULES: throttle < 0 = brake
    thr, brk, _ = dc.speed_command(0.9, 3.0, 0.0, 0.05, brake_kp=2.0, max_brake=0.6)
    assert thr == -0.6 and brk == 0.6                    # capped


def test_brake_mode_never_sends_exactly_zero_throttle():
    # exactly 0 is a hard stop on the HERCULES Husky; brake mode floors the PI throttle instead
    thr, brk, _ = dc.speed_command(0.9, 0.95, -1.67, 0.05, ki=0.3, brake_kp=2.0, brake_deadband=0.05)
    assert thr == 0.02 and brk == 0.0
    thr, _, _ = dc.speed_command(0.9, 0.95, -1.67, 0.05, ki=0.3)       # brake off: the old clip to 0 is kept
    assert thr == 0.0


def test_lane_reference_projection_and_sign():
    rx, ry, xte = dc.lane_reference(10.0, 2.0, 0.0, 0.0, 0.0)        # heading north, 2 m east = right
    assert (rx, ry) == (10.0, 0.0) and xte == 2.0
    rx, ry, xte = dc.lane_reference(1.0, 5.0, 0.0, 0.0, math.pi / 2)  # heading east, 1 m north = left
    assert math.isclose(rx, 0.0, abs_tol=1e-12) and math.isclose(ry, 5.0) and math.isclose(xte, -1.0)


def test_floor_without_brake_never_sends_zero_and_never_brakes():
    # 2026-10-02: slow uphill/flat drives use the brake off with a floor (brake mode cycled into hard stops at 0.5 m/s)
    for v in (0.5, 0.8, 1.2, 3.0):
        thr, brk, _ = dc.speed_command(0.5, v, -1.67, 0.05, ki=0.3, min_throttle=0.02)
        assert thr >= 0.02 and brk == 0.0
    thr, brk, _ = dc.speed_command(0.5, 3.0, 0.0, 0.05, ki=0.3, min_throttle=0.02)
    assert thr == 0.02 and brk == 0.0


def test_gate_reported_speed_floor_scales_with_the_target():
    assert dc.gate_speed_floor(0.9) == 0.5 and dc.gate_speed_floor(None) == 0.5   # 0.9 m/s drives: unchanged
    assert math.isclose(dc.gate_speed_floor(0.5), 0.3)
    printed = [0.42, 0.47, 0.48, 0.49, 0.55, 0.6, 0.62]      # a 0.5 m/s drive: half the samples are <= 0.5
    assert math.isclose(dc.gate_reported_speed(printed, 0.5), 0.49)   # the old fixed 0.5 floor gave 0.6
    assert math.isclose(dc.gate_reported_speed(printed), 0.6)
    assert dc.gate_reported_speed([0.1, 0.2], 0.9) is None

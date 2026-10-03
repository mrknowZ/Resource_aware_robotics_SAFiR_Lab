"""Software gimbal maths (scripts/gimbal.py): the stabilised camera points straight down whatever the drone attitude."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import gimbal as g  # noqa: E402


def body(roll_deg, pitch_deg, yaw_deg):
    """ZYX attitude as AirSim builds it: yaw * pitch * roll."""
    return g.qmul(g.qmul(g.q_axis('z', math.radians(yaw_deg)), g.q_axis('y', math.radians(pitch_deg))),
                  g.q_axis('x', math.radians(roll_deg)))


def test_body_fixed_mount_is_nadir_only_when_level():
    mount = g.q_axis('y', math.radians(-90))
    assert g.optical_axis_tilt_deg(g.qmul(body(0, 0, 37), mount)) < 1e-6
    assert abs(g.optical_axis_tilt_deg(g.qmul(body(4, 0, 37), mount)) - 4.0) < 1e-6


def test_gimbal_cancels_roll_and_pitch_and_keeps_yaw():
    for r, p, y in [(0, 0, 0), (5, -3, 30), (-8, 6, -120), (2.5, 9, 179)]:
        qb = body(r, p, y)
        world = g.qmul(qb, g.gimbal_relative(qb))
        assert g.optical_axis_tilt_deg(world) < 1e-6
        # image 'up' (camera -z after the -90 deg pitch maps to body forward) keeps the drone's heading
        up = g.rotate(world, np.array([0.0, 0.0, -1.0]))
        assert abs(math.degrees(math.atan2(up[1], up[0])) - y) < 1e-6 or abs(abs(y) - 180) < 1e-6


def test_level_drone_needs_the_normal_mount():
    qb = body(0, 0, 63)
    rel = g.gimbal_relative(qb)
    mount = g.q_axis('y', math.radians(-90))
    assert min(np.abs(rel - mount).max(), np.abs(rel + mount).max()) < 1e-9

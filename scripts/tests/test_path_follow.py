"""Offline tests of scripts/path_follow.py: a unicycle model (0.9 m/s, steering = kp * heading error, yaw rate
limited) is driven along known paths. Run: PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -m pytest scripts/tests/test_path_follow.py -q"""
import math

import pytest

from scripts.path_follow import PathFollower


def drive(points, start, heading, speed=0.9, kp=0.9, max_rate=1.0, dt=0.05, t_max=200.):
    f = PathFollower(points)
    x, y, yaw = start[0], start[1], heading
    xtes, s_prev, t = [], 0., 0.
    while t < t_max:
        want, xte, s, done = f.update(x, y)
        assert s >= s_prev - 1e-9            # progress never goes backwards
        s_prev = s; xtes.append(xte)
        if done:
            return True, xtes, (x, y)
        err = math.atan2(math.sin(want - yaw), math.cos(want - yaw))
        yaw += max(-max_rate, min(max_rate, kp * err * 1.5)) * dt
        x += speed * math.cos(yaw) * dt; y += speed * math.sin(yaw) * dt
        t += dt
    return False, xtes, (x, y)


def test_straight_converges_from_offset():
    ok, xte, end = drive([(0, 0), (20, 0)], (0, 0.5), 0.)
    assert ok and max(xte[-100:]) < 0.05 and abs(end[0] - 20) < 0.6


def test_l_shaped_path():
    ok, xte, end = drive([(0, 0), (10, 0), (10, 10)], (0, 0), 0.)
    assert ok and max(xte) < 1.0 and math.dist(end, (10, 10)) < 0.6


def test_u_turn_does_not_skip_ahead():
    ok, xte, end = drive([(0, 0), (10, 0), (10, 3), (0, 3)], (0, 0), 0.)
    assert ok and math.dist(end, (0, 3)) < 0.6


def test_initial_heading_and_bad_input():
    assert math.isclose(PathFollower([(0, 0), (0, 5)]).initial_heading(), math.pi / 2)
    with pytest.raises(ValueError):
        PathFollower([(1, 1), (1, 1)])

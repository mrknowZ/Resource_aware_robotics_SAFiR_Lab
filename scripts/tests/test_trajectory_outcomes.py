"""Tests for scripts/trajectory_outcomes.py pure functions (synthetic tracks; no capture, no simulator)."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import trajectory_outcomes as to  # noqa: E402


def test_crossing_times_attributes_a_stall_to_its_window():
    t = np.array([0.0, 1, 2, 3, 4, 5])
    s = np.array([0.0, 1, 2, 2, 2, 3])          # stalled at 2 m from t = 2 to t = 4
    c = to.crossing_times(t, s, [1.5, 2.0, 2.5, 3.5])
    assert np.allclose(c[:3], [1.5, 2.0, 4.5])  # 2.5 m is reached only after the stall
    assert math.isnan(c[3])


def test_windows_constant_speed_phases_and_times():
    t = np.arange(0, 20.0001, 0.2)
    s = 0.9 * t
    w = to.windows_from_track(t, s, 2.5)
    assert [x["phase"] for x in w] == ["start"] + ["cruise"] * 5 + ["end"]   # remainder 0.45 m < 0.5 m: no tail
    assert all(abs((x["t1"] - x["t0"]) - 2.5 / 0.9) < 1e-9 for x in w)


def test_stuck_drive_ends_with_a_stall_window_to_the_last_pose():
    t = np.arange(0, 12.0001, 0.2)
    s = np.minimum(0.9 * t, 6.0)                # stuck at 6 m from t = 6.67 s to the end
    w = to.windows_from_track(t, s, 2.5, stuck=True)
    assert w[-1]["phase"] == "stall" and w[-1]["t1"] == 12.0
    assert abs(w[-1]["a"] - 5.05) < 1e-9 and w[-1]["b"] == 6.0
    v = (w[-1]["b"] - w[-1]["a"]) / (w[-1]["t1"] - w[-1]["t0"])
    assert v < 0.2                              # the stall shows as a very slow window


def test_roll_pitch_from_quaternions():
    r10 = [math.cos(math.radians(5)), math.sin(math.radians(5)), 0, 0]
    p5 = [math.cos(math.radians(2.5)), 0, math.sin(math.radians(2.5)), 0]
    roll, pitch = to.roll_pitch_deg([r10, p5])
    assert np.allclose(roll, [10, 0], atol=1e-9) and np.allclose(pitch, [0, 5], atol=1e-9)


def test_distance_to_polyline():
    poly = [[0, 0], [10, 0], [10, 10]]
    d = to.distance_to_polyline([[5, 2], [12, 5], [-3, 0]], poly)
    assert np.allclose(d, [2, 2, 3])


def test_time_lost_equals_the_extra_time_of_a_slow_stretch():
    t = np.arange(0, 19.0001, 0.01)
    s = np.where(t <= 10, 0.9 * t, np.where(t <= 14, 9 + 0.45 * (t - 10), 10.8 + 0.9 * (t - 14)))
    d = to.drive_summary(t, s, to.windows_from_track(t, s, 2.5), 0.9, stuck=False)
    assert abs(d["time_lost_s"] - 2.0) < 0.02   # 1.8 m at half speed costs 2 s


def test_cluster_bootstrap_on_identical_drives_has_no_spread():
    rows = [{"drive": f"d{i}", "surface": s, "x": v} for i in range(5) for s, v in (("smooth", 1.0), ("rock", 2.0))]
    res = to.cluster_bootstrap(rows, "x", ["rock", "smooth"], "smooth", n_boot=200)
    assert res["smooth"]["mean"] == 1.0 and res["rock"]["mean"] == 2.0
    assert res["rock"]["minus_smooth"]["diff"] == 1.0 and res["rock"]["minus_smooth"]["ci95"] == [1.0, 1.0]


def test_surface_of():
    assert to.surface_of(["smooth"] * 3) == "smooth"
    assert to.surface_of(["smooth", "gap", "gap"]) == "boundary"


def test_moving_speed_constant_and_dip():
    t = np.arange(0, 10.0001, 0.2)
    v = np.full(len(t) - 1, 0.9)
    v[20:25] = 0.3                              # a one-second dip
    s = np.r_[0.0, np.cumsum(v * 0.2)]
    m = to.moving_speed(t, s, 1.0)
    assert len(m) == len(t)
    assert np.allclose(m[:15], 0.9) and np.allclose(m[-15:], 0.9)
    assert abs(m.min() - 0.3) < 1e-9            # a 1 s average still sees a 1 s dip


def test_ground_height_finds_an_obstacle_above_a_tilted_ground():
    rng = np.random.default_rng(0)
    xy = rng.uniform(-9, 9, (3000, 2))
    z = 0.39 + 0.03 * xy[:, 0]                  # sensor 0.39 m above ground, ground tilted (NED: z down)
    obst = np.array([[5.0, 1.0, 0.39 + 0.15 - 0.8]])   # 0.8 m above the ground at x = 5
    p = np.vstack([np.c_[xy, z], obst])
    h = to.ground_height(p)
    assert np.abs(h[:-1]).max() < 1e-6 and abs(h[-1] - 0.8) < 1e-6

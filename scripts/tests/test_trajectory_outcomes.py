"""Tests for scripts/trajectory_outcomes.py pure functions (synthetic tracks; no capture, no simulator)."""
import json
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


# ---- 2026-10-06 additions (Step 3 preparation): curvature, grade, substep wheel energy, flags, bare layouts ----

def test_polyline_curvature_of_a_circle_and_a_line():
    ph = np.linspace(0, np.pi, 60)
    circ = np.c_[4 * np.cos(ph), 4 * np.sin(ph)]
    k = to.polyline_curvature(circ)
    assert k[0] == 0 and k[-1] == 0 and np.allclose(k[1:-1], 0.25, rtol=1e-3)
    assert np.allclose(to.polyline_curvature([[0, 0], [1, 0], [2, 0], [3, 0]]), 0)
    assert np.allclose(to.polyline_curvature([[0, 0], [5, 0]]), 0)


def test_window_ref_and_heading_curvature():
    ph = np.linspace(0, np.pi / 2, 40)
    circ = np.c_[5 * np.cos(ph), 5 * np.sin(ph)]
    kv = to.polyline_curvature(circ)
    assert abs(to.window_ref_curvature(circ, kv, circ[10:20] + 0.05) - 0.2) < 1e-3
    yaw = ph + np.pi / 2                        # heading along a circle of radius 5 advances 1 rad per 5 m
    s = 5 * ph
    assert abs(to.heading_curvature(yaw, s) - 0.2) < 1e-9
    assert to.heading_curvature([0.0, 0.0], [0.0, 0.05]) is None
    wrapped = np.angle(np.exp(1j * np.linspace(3.0, 3.4, 10)))   # crosses +-pi: must be unwrapped
    assert abs(to.heading_curvature(wrapped, np.linspace(0, 2, 10)) - 0.2) < 1e-9


def _write_power(h, t, e_shaft_rear, e_trac_rear, substeps=True):
    cols = ["t"] + [f"Ess_{w}" for w in ("fl", "fr", "rl", "rr")] + [f"Etr_{w}" for w in ("fl", "fr", "rl", "rr")] \
        + ["ss_substeps"]
    z = np.zeros_like(t)
    d = np.c_[t, z, z, e_shaft_rear, e_shaft_rear, z, z, e_trac_rear, e_trac_rear,
              np.arange(len(t)) * (4 if substeps else 0)]
    with open(h / "power.txt", "w") as f:
        f.write("# " + " ".join(cols) + "\n")
        np.savetxt(f, d)


def test_read_power_and_energy_between(tmp_path):
    t = np.linspace(0, 10, 101)
    _write_power(tmp_path, t, 3.0 * t, 1.0 * t)           # FIXTURE: 3 W shaft and 1 W traction per rear wheel
    pw = to.read_power(tmp_path)
    assert abs(to.energy_between(pw, "Ess_sum", 2.0, 4.5) - 15.0) < 1e-9
    assert abs(to.energy_between(pw, "Etr_sum", 2.0, 4.5) - 5.0) < 1e-9
    assert to.energy_between(pw, "Ess_sum", -1.0, 4.5) is None    # outside the log: no number invented
    _write_power(tmp_path, t, 3.0 * t, 1.0 * t, substeps=False)
    assert to.read_power(tmp_path) is None                       # counters present but never ran
    (tmp_path / "power.txt").write_text("# t E_fl E_fr E_rl E_rr\n0 0 0 0 0\n1 1 1 1 1\n")
    assert to.read_power(tmp_path) is None                       # pre-substep capture: no substep energy


def test_window_flags_keep_and_mark():
    assert to.window_flags({"ratio_reach": 0.9, "v_min_1s": 0.8, "phase": "cruise", "kappa_drv": 0.01,
                            "grade_deg": 1.0, "collisions": 0}) == ""
    f = to.window_flags({"ratio_reach": 0.2, "v_min_1s": 0.0, "phase": "stall", "kappa_drv": 0.3,
                         "grade_deg": -4.0, "collisions": 1}).split(";")
    assert f == ["slow", "stopped", "stall", "turning", "steep", "collision"]
    assert to.window_flags({"ratio_reach": None, "v_min_1s": None, "phase": "cruise", "kappa_drv": None,
                            "grade_deg": None, "collisions": None}) == ""


def make_fixture_capture(root):
    """A synthetic, labelled FIXTURE capture (never data): a 4 m-radius quarter circle then a straight, climbing at 5 deg,
    0.8 m/s, stuck at the end; shaft energy 10 J/m and traction 4 J/m per rear wheel; IMU noise at 100 Hz."""
    cap = root / "20990101_000000_fixture_curve_capture"
    h = cap / "Husky1"
    h.mkdir(parents=True)
    ds, v, R = 0.02, 0.8, 4.0
    s = np.arange(0, 2 * np.pi * R / 4 + 8.0, ds)
    arc = s <= 2 * np.pi * R / 4
    ph = np.where(arc, s / R, np.pi / 2)
    n = np.where(arc, R * np.sin(ph), R + 0 * s)
    e = np.where(arc, R - R * np.cos(ph), R + (s - 2 * np.pi * R / 4))
    yaw = ph                                     # heading from north towards east
    stall = 4.0                                  # seconds standing still at the end (stuck)
    t = np.r_[s / v, s[-1] / v + np.arange(1, int(stall / 0.2) + 1) * 0.2]
    n, e, yaw, s_full = (np.r_[x, np.full(len(t) - len(s), x[-1])] for x in (n, e, yaw, s))
    z = -np.tan(np.radians(5.0)) * s_full        # NED: z down, so climbing = z decreasing
    q = np.c_[np.cos(yaw / 2), 0 * t, 0 * t, np.sin(yaw / 2)]
    k = np.r_[True, np.diff(t) > 0]
    pose = np.c_[t, n, e, z, q][k][::10]          # ~ 4-5 Hz like the captures
    np.savetxt(h / "pose_world_frame.txt", pose)
    ti = np.arange(0, t[-1], 0.01)
    rng = np.random.default_rng(1)
    np.savetxt(h / "imu.txt", np.c_[ti, rng.normal(0, 0.2, (len(ti), 6))])
    sp = np.interp(np.arange(0, t[-1] + 0.05, 0.05), t, s_full)
    tp = np.arange(0, t[-1] + 0.05, 0.05)
    _write_power(h, tp, 10.0 * sp, 4.0 * sp)
    wps = np.c_[n[: len(s)], e[: len(s)]][::25].tolist()
    (cap / "metadata.json").write_text(json.dumps({
        "domain": "fixture", "target_speed_m_s": 0.8, "stuck": "fixture stall", "drive_mode": "fixture",
        "path": {"path_name": "fixture_arc", "waypoints_ned": wps, "completed": False}}))
    (root / "layout.json").write_text(json.dumps({"frame": "fixture", "map": "fixture", "seed": None, "strips": []}))
    (cap / "route.json").write_text(json.dumps({"layout": str(root / "layout.json"), "layout_seed": None,
                                                "start_ne_planned": wps[0], "end_ne_planned": wps[-1]}))
    return cap


def test_fixture_capture_end_to_end(tmp_path, monkeypatch):
    """FIXTURE end to end. Uses the real check_capture when importable (herculesvenv); otherwise a stub that only
    provides track_distance and an IMU count, so the new columns (curvature, grade, energy, flags, bare) are tested."""
    try:
        import check_capture  # noqa: F401
    except Exception:
        import types
        stub = types.ModuleType("check_capture")
        stub.track_distance = lambda p: np.r_[0.0, np.cumsum(np.where(
            np.hypot(*np.diff(p[:, 1:3], axis=0).T) < 1e-3, 0.0, np.hypot(*np.diff(p[:, 1:3], axis=0).T)))]
        stub.segment_stats = lambda upd, s_upd, a, b: {"n": int(((s_upd >= a) & (s_upd < b)).sum()), "Mz": None}
        monkeypatch.setitem(sys.modules, "check_capture", stub)
    try:
        import analyze_drive_test  # noqa: F401
    except Exception:
        import types
        stub2 = types.ModuleType("analyze_drive_test")
        stub2.region_of = lambda n, e, layout: "unused"
        monkeypatch.setitem(sys.modules, "analyze_drive_test", stub2)
    cap = make_fixture_capture(tmp_path)
    rows, drive = to.analyze_capture(cap, 2.5)
    assert all(r["surface"] == "bare" for r in rows)
    assert rows[-1]["phase"] == "stall" and "stall" in rows[-1]["flags"]
    full = [r for r in rows if r["phase"] in ("start", "cruise", "end")]
    for r in full:
        assert abs(r["E_shaft_ss_J"] - 2 * 10.0 * 2.5) < 0.6      # 10 J/m per rear wheel, 2.5 m windows
        assert abs(r["E_trac_ss_J"] - 2 * 4.0 * 2.5) < 0.3
        assert abs(r["grade_deg"] - 5.0) < 0.1 and "steep" in r["flags"]
        assert r["energy_status"] == "unvalidated"
    arc_rows = [r for r in full if r["b_m"] < 2 * np.pi * 4.0 / 4 - 0.5]
    straight_rows = [r for r in full if r["a_m"] > 2 * np.pi * 4.0 / 4 + 1.5]
    assert arc_rows and straight_rows
    assert all(abs(r["kappa_drv"] - 0.25) < 0.03 and "turning" in r["flags"] for r in arc_rows)
    assert all(abs(r["kappa_ref"] - 0.25) < 0.05 for r in arc_rows)
    assert all(r["kappa_drv"] < 0.02 and r["kappa_ref"] < 0.02 for r in straight_rows)
    assert all(abs(r["v_real"] - 0.8) < 0.02 for r in full)
    assert drive["energy_status"] == "unvalidated" and drive["stuck"]

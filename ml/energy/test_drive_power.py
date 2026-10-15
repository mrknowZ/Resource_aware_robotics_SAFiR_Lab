"""drive_power: hand-checkable physics on synthetic tracks (explicitly synthetic, code tests only)."""
import numpy as np
import pytest

from ml.energy.drive_power import G, HUSKY_A200_DRIVE, mechanical_power, motion_from_pose


def straight(v=1.0, dz_per_m=0.0, T=20.0, dt=0.2):
    t = np.arange(0, T, dt)
    n = v * t
    return t, n, np.zeros_like(t), -dz_per_m * n, np.zeros_like(t)   # NED: climbing makes d more negative


def test_flat_constant_speed_is_rolling_only():
    t, n, e, d, yaw = straight(1.0)
    v, a, th, om = motion_from_pose(t, n, e, d, yaw)
    mid = slice(20, -20)
    pm = mechanical_power(v[mid], a[mid], th[mid], om[mid], ['asphalt'] * len(v[mid]))
    expect = 50.0 * G * 0.015 * 1.0
    assert np.allclose(pm['p_mech_w'], expect, rtol=1e-3)
    assert np.allclose(pm['p_turn_w'], 0.0) and np.allclose(pm['p_grade_w'], 0.0, atol=1e-6)


def test_uphill_adds_grade_power_and_downhill_is_negative():
    up = straight(1.0, dz_per_m=0.1)
    dn = straight(1.0, dz_per_m=-0.1)
    vals = []
    for t, n, e, d, yaw in (up, dn):
        v, a, th, om = motion_from_pose(t, n, e, d, yaw)
        vals.append(mechanical_power(v[30:-30], a[30:-30], th[30:-30], om[30:-30], ['grass'] * len(v[30:-30])))
    sin_th = 0.1 / np.hypot(1, 0.1)
    assert np.allclose(vals[0]['p_grade_w'], 50 * G * sin_th, rtol=1e-3)
    assert np.all(vals[1]['p_mech_w'] < 0)          # steep enough that gravity exceeds grass rolling resistance


def test_turning_in_place_costs_moment_times_rate():
    pm = mechanical_power([0.0], [0.0], [0.0], [0.5], ['grass'])
    expect = 0.5 * 50 * G * HUSKY_A200_DRIVE.wheelbase_m / 4 * 0.5
    assert pm['p_turn_w'][0] == pytest.approx(expect)


def test_unknown_surface_is_flagged_not_hidden():
    pm = mechanical_power([1.0, 1.0], [0, 0], [0, 0], [0, 0], ['grass', 'moon_dust'])
    assert list(pm['surface_known']) == [True, False]


def test_bad_time_stamps_rejected():
    with pytest.raises(ValueError):
        motion_from_pose([0, 1, 1], [0, 1, 2], [0, 0, 0], [0, 0, 0], [0, 0, 0])


def test_every_lake_surface_has_constants():
    # 2026-10-15: 'sand' was missing and silently used the unknown-surface default
    from ml.energy.drive_power import CRR_LITERATURE, MU_LAT_LITERATURE
    for s in ('sand', 'grass', 'smooth', 'fine_gravel', 'coarse_rock'):
        assert s in CRR_LITERATURE and s in MU_LAT_LITERATURE
    assert CRR_LITERATURE['sand'] > CRR_LITERATURE['grass']

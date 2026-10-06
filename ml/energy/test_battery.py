"""Unit tests for ml/energy/battery.py.

All inputs here are SYNTHETIC test values (hand-chosen numbers), used only to check the equations; none of them is
robot data. Run: PYTHONPATH=. PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -m pytest ml/energy/test_battery.py
"""
import math

import numpy as np
import pytest

from ml.energy.battery import (PARAM_SETS, Battery, BatteryParams, current_from_power, electrical_power,
                               get_params)

SRC = {f: 'synthetic test value' for f in ('capacity_ah', 'ocv_soc', 'ocv_v', 'r_int_ohm', 'v_cutoff', 'p_idle_w',
                                           'eta_drive', 'regen_fraction', 'soc_min')}


def synth(**kw):
    base = dict(name='synthetic', capacity_ah=10.0, ocv_soc=(0.0, 1.0), ocv_v=(20.0, 30.0), r_int_ohm=0.1,
                v_cutoff=21.0, p_idle_w=50.0, eta_drive=0.5, regen_fraction=0.0, soc_min=0.0, sources=SRC)
    base.update(kw)
    return BatteryParams(**base)


def test_electrical_power_motoring_braking_regen():
    assert electrical_power(100.0, 50.0, 0.5) == pytest.approx(250.0)
    assert electrical_power(-100.0, 50.0, 0.5) == pytest.approx(50.0)            # no regen by default
    assert electrical_power(-100.0, 50.0, 0.5, 0.4) == pytest.approx(50.0 - 0.4 * 0.5 * 100.0)
    np.testing.assert_allclose(electrical_power([0.0, 10.0], 5.0, 1.0), [5.0, 15.0])


def test_current_from_power_satisfies_v_times_i():
    e, r = 28.0, 0.07
    for p in (0.0, 60.0, 500.0, -100.0):
        i = float(current_from_power(p, e, r))
        assert (e - i * r) * i == pytest.approx(p, abs=1e-9)
    assert float(current_from_power(56.0, 28.0, 0.0)) == pytest.approx(2.0)


def test_current_from_power_infeasible_is_nan():
    e, r = 20.0, 0.1                     # max deliverable power = e^2 / (4 r) = 1000 W
    assert math.isnan(float(current_from_power(1000.1, e, r)))
    assert np.isfinite(float(current_from_power(999.9, e, r)))


def test_coulomb_counting_and_energy():
    b = Battery(synth(r_int_ohm=0.0), soc0=1.0)
    # 300 W at OCV 30 V -> 10 A; 36 s -> 0.1 Ah -> SoC drops by 0.01 (OCV changes slightly during the run)
    for _ in range(36):
        b.step(300.0, 1.0)
    assert b.ah_out == pytest.approx(0.1, rel=2e-3)
    assert b.soc == pytest.approx(1.0 - b.ah_out / 10.0)
    assert b.energy_j == pytest.approx(300.0 * 36, rel=1e-9)


def test_terminal_voltage_sag():
    p = synth()
    b = Battery(p, soc0=0.5)
    r = b.step(250.0, 1e-6)
    assert r.ocv_v == pytest.approx(25.0)
    assert r.voltage_v == pytest.approx(25.0 - r.current_a * 0.1)
    assert r.voltage_v * r.current_a == pytest.approx(250.0)


def test_cutoff_latches_depleted():
    b = Battery(synth(), soc0=0.12)      # OCV 21.2 V, cutoff 21 V
    r = b.step(1.0, 1.0)
    assert not r.depleted
    r = b.step(500.0, 1.0)               # sag ~ 2.6 V -> below cutoff
    assert r.depleted and 'cutoff' in b.reason
    r = b.step(1.0, 1.0)
    assert r.depleted and r.current_a == 0.0


def test_soc_floor_and_infeasible_power_deplete():
    b = Battery(synth(r_int_ohm=0.0, v_cutoff=0.0, soc_min=0.5), soc0=0.5001)
    for _ in range(10):
        b.step(300.0, 10.0)
    assert b.depleted and 'SoC' in b.reason
    b2 = Battery(synth(), soc0=0.5)
    assert b2.step(1e6, 1.0).depleted and 'infeasible' in b2.reason


def test_soc_from_ocv_roundtrip_and_init():
    p = synth()
    assert p.soc_from_ocv(p.ocv(0.37)) == pytest.approx(0.37)
    assert Battery(p, v_rest0=27.0).soc == pytest.approx(0.7)
    with pytest.raises(ValueError):
        Battery(p)


def test_step_mech_uses_power_split():
    p = synth(r_int_ohm=0.0)
    a, b = Battery(p, soc0=0.9), Battery(p, soc0=0.9)
    ra, rb = a.step_mech(100.0, 1.0), b.step(250.0, 1.0)
    assert ra.current_a == pytest.approx(rb.current_a)


def test_run_matches_steps():
    p = synth()
    pw = np.array([60.0, 120.0, 80.0, 300.0])
    o = Battery(p, soc0=0.8).run(pw, 2.0)
    b = Battery(p, soc0=0.8)
    for k, x in enumerate(pw):
        r = b.step(x, 2.0)
        assert o['voltage_v'][k] == pytest.approx(r.voltage_v)
        assert o['soc'][k] == pytest.approx(r.soc)


def test_param_validation():
    with pytest.raises(ValueError):
        synth(eta_drive=0.0)
    with pytest.raises(ValueError):
        synth(ocv_soc=(0.5, 0.2))
    with pytest.raises(ValueError):
        BatteryParams(name='x', capacity_ah=1, ocv_soc=(0, 1), ocv_v=(1, 2), r_int_ohm=0, v_cutoff=0, p_idle_w=0,
                      eta_drive=1, sources={})


def test_every_robot_parameter_has_a_source_and_placeholders_are_listed():
    for name, p in PARAM_SETS.items():
        assert get_params(name) is p
        for f in ('capacity_ah', 'ocv_soc', 'ocv_v', 'r_int_ohm', 'v_cutoff', 'p_idle_w', 'eta_drive',
                  'regen_fraction', 'soc_min'):
            assert p.sources[f].strip(), (name, f)
    jk = get_params('jackal_j100')
    assert 'eta_drive' in jk.placeholders() and 'r_int_ohm' not in jk.placeholders()
    assert jk.sources['r_int_ohm'].startswith('fitted from')
    assert 'r_int_ohm' in get_params('husky_a200').placeholders()
    with pytest.raises(KeyError):
        get_params('nope')


def test_with_override_marks_source():
    p = get_params('jackal_j100').with_(source_note='override (test)', eta_drive=0.7)
    assert p.eta_drive == 0.7 and p.sources['eta_drive'] == 'override (test)'
    assert 'eta_drive' not in p.placeholders()

"""Tests for the area-definition and reachable-path options of scripts/trajectory_test.py (synthetic inputs only;
no capture, no simulator). Notes: results/20261006_area_definition/README.md."""
import json
import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import trajectory_test as tt  # noqa: E402


def _rows():
    return [{'drive': 'to_H_lane_01', 'meas': {'area': 1200.0, 'd_min': 3.0}},
            {'drive': 'to_H_lane_02', 'meas': {'area': 1000.0, 'd_min': float('nan')}}]


def _plans():
    return {'seed1': {'drive_plan': 'x.json', 'paths': {
        'to_H_lane_01': {'area_m2': 1080.0, 'd_min_sim_m': 2.5},
        'to_H_lane_02': {'area_m2': 950.0, 'd_min_sim_m': None}}}}


def test_default_area_is_the_label_and_adds_no_keys():
    g = tt.geometry_scores(_rows(), _plans())
    assert set(g) == {'n', 'area_within_10pct', 'd_min_testable', 'd_min_within_075m', 'PASS', 'rows'}
    r = g['rows'][0]
    assert r['area_meas'] == 1200.0 and abs(r['area_err_pct'] - (-10.0)) < 1e-9
    assert set(r) == {'drive', 'area_pred', 'area_meas', 'area_err_pct', 'dmin_pred', 'dmin_meas', 'dmin_err_m'}
    assert g['area_within_10pct'] == 2 and g['d_min_testable'] == 1 and g['PASS']


def test_known_label_uses_survey_region_area():
    known = {'to_H_lane_01': {'area_all_m2': 1200.0, 'area_known_m2': 1000.0},
             'to_H_lane_02': {'area_all_m2': 1000.0, 'area_known_m2': 900.0}}
    g = tt.geometry_scores(_rows(), _plans(), known, 'v.json')
    r = g['rows'][0]
    assert r['area_meas'] == 1000.0 and abs(r['area_err_pct'] - 8.0) < 1e-9
    assert r['area_meas_label_all'] == 1200.0 and r['area_meas_validate_all'] == 1200.0
    assert g['area_label'] == 'known' and 'post_drive_diagnostic' not in g
    with pytest.raises(SystemExit):
        tt.geometry_scores(_rows(), _plans(), {'to_H_lane_01': known['to_H_lane_01']}, 'v.json')


def test_load_known_area_requires_every_scan_and_maps_capture_names(tmp_path):
    rec = {'capture': 'experiments/20261006_152226_to_H_lane_01_capture',
           'measured': {'area_all_m2': 10.0, 'area_known_m2': 8.0, 'd_min_m': 1.0}}
    p = tmp_path / 'validation.json'
    p.write_text(json.dumps({'every_nth_scan': 1, 'drives': {'L1': rec}}))
    assert tt.load_known_area(p)['to_H_lane_01']['area_known_m2'] == 8.0
    p.write_text(json.dumps({'every_nth_scan': 2, 'drives': {'L1': rec}}))
    with pytest.raises(SystemExit):
        tt.load_known_area(p)


def test_truncate_and_project_on_an_l_shaped_reference():
    ref = [[0.0, 0.0], [10.0, 0.0], [10.0, 10.0]]
    assert abs(tt.project_s(ref, 10.2, 4.0) - 14.0) < 0.06
    cut = tt.truncate_polyline(ref, 14.0)
    assert np.allclose(cut, [[0, 0], [10, 0], [10, 4]])
    assert tt.truncate_polyline(ref, 25.0) == ref                # beyond the end: full reference
    assert np.allclose(tt.truncate_polyline(ref, 10.0), [[0, 0], [10, 0]])


def test_reach_plans_cut_only_non_completed_drives_and_are_marked_post_drive(tmp_path):
    for name, last_ne in (('a', (0.0, 30.0)), ('b', (0.1, 12.0))):   # (N, E) of the last pose
        cap = tmp_path / f'20261006_000000_{name}_capture' / 'Husky1'
        cap.mkdir(parents=True)
        np.savetxt(cap / 'pose_world_frame.txt', [[0, 0, 0, 0, 1, 0, 0, 0], [1, *last_ne, 0, 1, 0, 0, 0]])
    refs = {n: {'capture': str(tmp_path / f'20261006_000000_{n}_capture'), 'layout_seed': 1, 'v_ref': 0.9,
                'fixed_throttle': None, 'ref_en': [[0.0, 0.0], [30.0, 0.0]]} for n in ('a', 'b')}
    (tmp_path / 'refs.json').write_text(json.dumps(refs))
    (tmp_path / 'drives.csv').write_text('drive,capture,completed\n'
                                         f"a,{refs['a']['capture']},True\nb,{refs['b']['capture']},False\n")
    tt.cmd_reach_plans(type('A', (), {'refs': tmp_path / 'refs.json', 'drives': tmp_path / 'drives.csv',
                                      'out': tmp_path / 'out'}))
    plan = json.loads((tmp_path / 'out' / 'reach_plan_seed1.json').read_text())
    assert 'post_drive_information' in plan
    assert plan['paths']['a']['waypoints_en'] == [[0.0, 0.0], [30.0, 0.0]]
    assert np.allclose(plan['paths']['b']['waypoints_en'], [[0, 0], [12, 0]], atol=0.06)   # (E, N) = (12, 0.1)
    assert not plan['reach']['b']['completed'] and math.isclose(plan['reach']['b']['reached_s_m'], 12.0, abs_tol=0.06)
    # a plans.json made from it is detected as post-drive; a normal one is not
    g = {'seed1': {'drive_plan': str(tmp_path / 'out' / 'reach_plan_seed1.json'), 'paths': {}},
         'pre': {'drive_plan': str(tmp_path / 'refs.json'), 'paths': {}}}
    assert tt.post_drive_plans(g) == ['seed1']
    out = tt.geometry_scores([], {'seed1': {'paths': {}}}, post=['seed1'])
    assert out['post_drive_diagnostic'] and 'post-drive' in out['note']

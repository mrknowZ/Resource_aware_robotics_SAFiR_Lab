"""Fixture-only tests of scripts/positive_control_pipeline.py's geometry, frame
conversion and oracle statistics. No research data is used and nothing is trained.
"""
import math

import numpy as np
import pytest

from ml.aerial_features.hercules_import import ned_pose_row_to_enu
from scripts.positive_control_pipeline import (
    ci95,
    classify_point,
    cluster_bootstrap_rmse_mae,
    compute_labels,
    enu_xy_to_ne,
    labels_from_terrain_field,
    point_in_polygon,
    point_segment_distance,
    polygon_boundary_distance,
    step_oracle,
    summarize_by_surface,
)

SQUARE = [(0.0, 0.0), (0.0, 10.0), (10.0, 10.0), (10.0, 0.0)]  # (n, e), a 10x10 m square


# ---------------------------------------------------------------------------
# NED/ENU frame handling: round-trip against the real importer's conversion.
# ---------------------------------------------------------------------------


def test_ned_to_enu_roundtrip_matches_importer():
    """A world-NED pose row's (north, east) must be recoverable from the ENU pair the
    importer actually produces -- this is the exact conversion build_route_dataset.py's
    datasets carry as ``xy_yaw``."""
    # t, x_n (north), y_n (east), z_n (down), qw, qx, qy, qz (identity: yaw_ned=0)
    row = [0.0, 5.0, -2.0, -10.0, 1.0, 0.0, 0.0, 0.0]
    t, x_e, y_n, yaw_e, h = ned_pose_row_to_enu(row)
    assert x_e == pytest.approx(row[2])   # east = y_ned
    assert y_n == pytest.approx(row[1])   # north = x_ned
    n, e = enu_xy_to_ne(x_e, y_n)
    assert n == pytest.approx(row[1])
    assert e == pytest.approx(row[2])


def test_enu_xy_to_ne_several_points():
    for x_east, y_north in [(0.0, 0.0), (3.0, -4.0), (-7.5, 12.25)]:
        n, e = enu_xy_to_ne(x_east, y_north)
        assert (n, e) == (y_north, x_east)


# ---------------------------------------------------------------------------
# Point-in-polygon and boundary distance.
# ---------------------------------------------------------------------------


def test_point_in_polygon_inside_outside():
    assert point_in_polygon((5.0, 5.0), SQUARE) is True
    assert point_in_polygon((-1.0, 5.0), SQUARE) is False
    assert point_in_polygon((15.0, 5.0), SQUARE) is False


def test_point_segment_distance_endpoints_and_perpendicular():
    a, b = (0.0, 0.0), (10.0, 0.0)
    assert point_segment_distance((5.0, 3.0), a, b) == pytest.approx(3.0)
    assert point_segment_distance((-2.0, 0.0), a, b) == pytest.approx(2.0)
    assert point_segment_distance((12.0, 0.0), a, b) == pytest.approx(2.0)


def test_polygon_boundary_distance_center_and_edge():
    assert polygon_boundary_distance((5.0, 5.0), SQUARE) == pytest.approx(5.0)
    assert polygon_boundary_distance((0.5, 5.0), SQUARE) == pytest.approx(0.5)
    assert polygon_boundary_distance((-3.0, 5.0), SQUARE) == pytest.approx(3.0)


# ---------------------------------------------------------------------------
# classify_point: surface / boundary / none, including the overlap case.
# ---------------------------------------------------------------------------

STRIP_A = {'name': 'A', 'surface': 'smooth', 'polygon_ne_m': SQUARE}
STRIP_B = {'name': 'B', 'surface': 'rough',
           'polygon_ne_m': [(0.0, 10.0), (0.0, 20.0), (10.0, 20.0), (10.0, 10.0)]}  # adjacent, shares edge e=10


def test_classify_point_clear_interior():
    surf, strip, dist = classify_point(5.0, 5.0, [STRIP_A, STRIP_B], boundary_margin_m=1.0)
    assert (surf, strip) == ('smooth', 'A')
    assert dist == pytest.approx(5.0)


def test_classify_point_near_own_edge_is_boundary():
    surf, strip, dist = classify_point(5.0, 9.5, [STRIP_A, STRIP_B], boundary_margin_m=1.0)
    assert surf == 'boundary'
    assert dist == pytest.approx(0.5)


def test_classify_point_outside_but_near_edge_is_boundary():
    surf, strip, dist = classify_point(5.0, -0.5, [STRIP_A, STRIP_B], boundary_margin_m=1.0)
    assert surf == 'boundary'
    assert dist == pytest.approx(0.5)


def test_classify_point_far_outside_is_none():
    surf, strip, dist = classify_point(5.0, -50.0, [STRIP_A, STRIP_B], boundary_margin_m=1.0)
    assert surf == 'none'
    assert strip is None


def test_classify_point_overlapping_strips_is_boundary():
    overlap = {'name': 'C', 'surface': 'other',
               'polygon_ne_m': [(2.0, 2.0), (2.0, 8.0), (8.0, 8.0), (8.0, 2.0)]}  # inside A entirely
    surf, strip, dist = classify_point(5.0, 5.0, [STRIP_A, overlap], boundary_margin_m=1.0)
    assert surf == 'boundary'


def test_classify_point_exactly_on_shared_edge_is_boundary_not_none():
    # e = 10.0 is on the shared edge between A and B; ray-casting will assign it to
    # at most one polygon, but it must never be more than 1 m from a boundary.
    surf, strip, dist = classify_point(5.0, 10.0, [STRIP_A, STRIP_B], boundary_margin_m=1.0)
    assert surf == 'boundary'
    assert dist == pytest.approx(0.0, abs=1e-9)


# ---------------------------------------------------------------------------
# compute_labels / labels_from_terrain_field / summarize_by_surface.
# ---------------------------------------------------------------------------


def _sample(patch_id, run_id, x_east, y_north, mz, terrain='gravel'):
    return {'patch_id': patch_id, 'run_id': run_id, 'xy_yaw': [x_east, y_north, 0.0],
            'Mz': mz, 'terrain': terrain}


def test_compute_labels_assigns_strip_by_ne_position():
    # samples given as (x_east, y_north); strip A is n in [0,10], e in [0,10].
    # n = y_north, e = x_east (enu_xy_to_ne), so pick x_east=5 (e), y_north=5 (n) -> inside A.
    samples = [_sample('p1', 'R1', 5.0, 5.0, 0.01), _sample('p2', 'R1', 15.0, 5.0, 0.02)]
    layout = {'strips': [STRIP_A, STRIP_B]}
    labels = compute_labels(samples, layout, boundary_margin_m=1.0)
    assert labels['p1']['surface'] == 'smooth'
    assert labels['p1']['n_m'] == pytest.approx(5.0)
    assert labels['p1']['e_m'] == pytest.approx(5.0)
    assert labels['p2']['surface'] == 'rough'  # e=15 -> n=5,e=15 falls in strip B (n0-10,e10-20)
    summary = summarize_by_surface(labels)
    assert summary['smooth']['count'] == 1
    assert summary['rough']['count'] == 1


def test_labels_from_terrain_field_uses_recorded_terrain():
    samples = [_sample('p1', 'R1', 0.0, 0.0, 0.05, terrain='asphalt'),
               _sample('p2', 'R2', 0.0, 0.0, 0.10, terrain='gravel')]
    labels = labels_from_terrain_field(samples)
    assert labels['p1']['surface'] == 'asphalt'
    assert labels['p2']['surface'] == 'gravel'
    assert labels['p1']['strip'] is None and labels['p1']['n_m'] is None


# ---------------------------------------------------------------------------
# Cluster bootstrap statistics.
# ---------------------------------------------------------------------------


def test_cluster_bootstrap_zero_error_when_prediction_equals_target():
    rows = [{'run_id': f'R{i % 3}', 'target': float(i), 'pred': float(i)} for i in range(9)]
    rmse, mae, rmse_boot, mae_boot = cluster_bootstrap_rmse_mae(rows, 'pred', n_boot=200, seed=1)
    assert rmse == pytest.approx(0.0)
    assert mae == pytest.approx(0.0)
    assert all(v == pytest.approx(0.0) for v in rmse_boot)


def test_cluster_bootstrap_ci_reproducible_with_same_seed():
    rng = np.random.default_rng(0)
    rows = [{'run_id': f'R{i % 4}', 'target': float(rng.normal()), 'pred': float(rng.normal())}
            for i in range(40)]
    r1 = cluster_bootstrap_rmse_mae(rows, 'pred', n_boot=500, seed=7)
    r2 = cluster_bootstrap_rmse_mae(rows, 'pred', n_boot=500, seed=7)
    assert r1[2] == r2[2]  # identical bootstrap RMSE draws given the same seed


def test_ci95_empty_and_normal():
    assert all(math.isnan(v) for v in ci95([]))
    lo, hi = ci95(list(range(100)))
    assert lo < hi


def test_oracle_step_refuses_non_mz_metric(tmp_path):
    """surface_labels.json holds Mz only, so an oracle for a Momega run would compare
    Momega models against an Mz oracle; the step must stop instead (added 2026-09-29)."""
    from types import SimpleNamespace
    with pytest.raises(SystemExit, match='Mz only'):
        step_oracle(SimpleNamespace(metric='Momega', force=False), tmp_path, tmp_path, tmp_path / 'log.md')

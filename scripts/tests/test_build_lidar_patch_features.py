"""Synthetic fixtures for geometry code only; never research measurements."""
import importlib.util
from pathlib import Path

import numpy as np


SPEC = importlib.util.spec_from_file_location(
    'build_lidar_patch_features', Path(__file__).resolve().parents[1] / 'field' / 'build_lidar_patch_features.py')
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


def test_known_plane_and_obstacle_are_recovered_from_fixture():
    rng = np.random.default_rng(14)
    xy = rng.uniform(-0.72, 0.72, (800, 2))
    z = -0.30 + 0.10 * xy[:, 0] - 0.05 * xy[:, 1] + rng.normal(0, 0.006, len(xy))
    p = np.c_[xy, z]
    p[:100, 2] += 0.35   # fixture obstacle, excluded from ground plane
    got = MOD.geometry(p, (0, 0), 0)
    assert got['valid'] == 1
    assert abs(got['slope_along_deg'] - np.degrees(np.arctan(.10))) < 1
    assert abs(got['slope_cross_deg'] - np.degrees(np.arctan(-.05))) < 1
    assert got['plane_residual_m'] < .02
    assert got['step_obstacle_height_m'] > .03


def test_sparse_patch_is_invalid_not_zero_filled():
    got = MOD.geometry(np.zeros((3, 3)), (0, 0), 0)
    assert got['valid'] == 0
    assert got['reason'] == 'too_few_points'
    assert got['roughness_m'] is None

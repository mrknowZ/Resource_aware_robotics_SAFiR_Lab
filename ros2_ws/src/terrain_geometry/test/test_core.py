"""Unit tests for terrain_geometry.core and terrain_geometry.visualization."""
import math
import numpy as np
import pytest

from terrain_geometry.core import Parameters, rotation, transform, estimate
from terrain_geometry.visualization import surface_mesh


def test_parameters_validation():
    # Default parameters should construct without error
    p = Parameters()
    assert p.resolution == 0.4
    assert p.width_m == 24.0

    # Invalid parameter checks
    with pytest.raises(ValueError):
        Parameters(resolution=-0.1)
    with pytest.raises(ValueError):
        Parameters(slope_limit_deg=95.0)
    with pytest.raises(ValueError):
        Parameters(min_points=0)
    with pytest.raises(ValueError):
        Parameters(width_m=0.5, resolution=0.4)  # width_m < 3 * resolution


def test_rotation_and_transform():
    # Identity quaternion [0, 0, 0, 1]
    rot_id = rotation([0.0, 0.0, 0.0, 1.0])
    np.testing.assert_allclose(rot_id, np.eye(3), atol=1e-7)

    # Invalid quaternion
    with pytest.raises(ValueError):
        rotation([0.0, 0.0, 0.0, 0.0])
    with pytest.raises(ValueError):
        rotation([np.nan, 0.0, 0.0, 1.0])

    # Transform test: 90 degree rotation about Z and translation
    pts = np.array([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0]])
    q_z90 = [0.0, 0.0, np.sin(np.pi / 4), np.cos(np.pi / 4)]
    t = [10.0, 20.0, 30.0]
    transformed = transform(pts, t, q_z90)

    # (1, 0, 0) rotated by 90 deg about Z becomes (0, 1, 0) + (10, 20, 30) = (10, 21, 30)
    np.testing.assert_allclose(transformed[0], [10.0, 21.0, 30.0], atol=1e-6)


def test_estimate_flat_ground():
    p = Parameters(resolution=0.5, width_m=6.0, min_points=3, min_neighbors=6)
    # Generate points on a flat plane z = 1.5
    xs = np.linspace(-2.5, 2.5, 50)
    ys = np.linspace(-2.5, 2.5, 50)
    xv, yv = np.meshgrid(xs, ys)
    zv = np.full_like(xv, 1.5)
    points = np.column_stack([xv.ravel(), yv.ravel(), zv.ravel()])

    res = estimate(points, center_xy=[0.0, 0.0], p=p)
    elev = res['elevation']
    valid = np.isfinite(elev)
    assert np.any(valid)
    np.testing.assert_allclose(elev[valid], 1.5, atol=1e-5)

    # Slopes should be near 0
    slopes = res['slope_deg'][valid]
    np.testing.assert_allclose(slopes, 0.0, atol=1e-4)

    # Costs should be zero / low risk
    costs = res['cost'][valid]
    assert np.all(costs == 0)


def test_estimate_steep_slope_obstacle():
    # Slope of 30 degrees exceeds default limit of 20 degrees
    p = Parameters(resolution=0.5, width_m=6.0, slope_limit_deg=20.0, min_points=3, min_neighbors=6)
    xs = np.linspace(-2.5, 2.5, 50)
    ys = np.linspace(-2.5, 2.5, 50)
    xv, yv = np.meshgrid(xs, ys)
    # tan(30 deg) ~ 0.57735
    zv = xv * np.tan(np.radians(30.0))
    points = np.column_stack([xv.ravel(), yv.ravel(), zv.ravel()])

    res = estimate(points, center_xy=[0.0, 0.0], p=p)
    valid = np.isfinite(res['elevation'])
    assert np.any(valid)

    # Checked slope should match ~30 deg (allowing for boundary window discretization)
    slopes = res['slope_deg'][valid]
    np.testing.assert_allclose(np.median(slopes), 30.0, atol=1.0)
    assert np.all(slopes >= 25.0)

    # Because slope (>= 25 deg) >= slope_limit_deg (20 deg), cost must be 100
    costs = res['cost'][valid]
    assert np.all(costs == 100)


def test_estimate_step_discontinuity():
    # Flat ground with a step discontinuity of 0.4 m (>= step_height_m 0.20 m)
    p = Parameters(resolution=0.5, width_m=6.0, step_height_m=0.20, min_points=3, min_neighbors=6)
    xs = np.linspace(-2.5, 2.5, 50)
    ys = np.linspace(-2.5, 2.5, 50)
    xv, yv = np.meshgrid(xs, ys)
    zv = np.where(xv > 0, 0.4, 0.0)
    points = np.column_stack([xv.ravel(), yv.ravel(), zv.ravel()])

    res = estimate(points, center_xy=[0.0, 0.0], p=p)
    # Along the boundary cells, step height should be detected and cost flagged as 100
    boundary_costs = res['cost']
    assert 100 in boundary_costs


def test_surface_mesh_generation():
    p = Parameters(resolution=0.5, width_m=4.0)
    xs = np.linspace(-1.5, 1.5, 20)
    ys = np.linspace(-1.5, 1.5, 20)
    xv, yv = np.meshgrid(xs, ys)
    zv = np.full_like(xv, 0.0)
    points = np.column_stack([xv.ravel(), yv.ravel(), zv.ravel()])

    res = estimate(points, center_xy=[0.0, 0.0], p=p)
    verts, cols = surface_mesh(res)

    assert len(verts) > 0
    assert verts.shape[1] == 3
    assert cols.shape[1] == 4
    assert len(verts) == len(cols)


if __name__ == "__main__":
    test_parameters_validation()
    test_rotation_and_transform()
    test_estimate_flat_ground()
    test_estimate_steep_slope_obstacle()
    test_estimate_step_discontinuity()
    test_surface_mesh_generation()
    print("ALL 6 TESTS PASSED")


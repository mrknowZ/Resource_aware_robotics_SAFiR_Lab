"""Unit tests for ml/costmap/costmap.py on hand-built maps with known answers.

Run: PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -m pytest ml/costmap/test_costmap.py -v
"""
import math

import numpy as np
import pytest
from PIL import Image

from ml.aerial_features.pipeline import aligned_patch
from ml.costmap.costmap import (Grid, combine_frames, depth_heights, dijkstra, fuse_footprints, inflate, nadir_world_to_pixel, obstacle_cells, patch_inside,
                                path_label_fractions, path_profile, straight_path)


def test_homography_north_up_east_right():
    h = nadir_world_to_pixel((10., 20.), 0., 0.05, 1000, 1000)
    def px(x, y):
        q = h @ [x, y, 1.]; return q[:2] / q[2]
    assert np.allclose(px(10, 20), [500, 500])
    assert np.allclose(px(11, 20), [520, 500])   # 1 m east -> 20 px right
    assert np.allclose(px(10, 21), [500, 480])   # 1 m north -> 20 px up


def test_homography_yaw_rotates_image_up_to_heading():
    h = nadir_world_to_pixel((0., 0.), math.pi / 2, 0.1, 100, 100)  # drone facing east
    q = h @ [1., 0., 1.]
    assert np.allclose(q[:2] / q[2], [50, 40])   # east is now image up


def test_aligned_patch_reads_the_right_ground():
    # A 200x200 image, 0.05 m/px, centred on (0,0): left half (west) black, right half (east) white.
    a = np.zeros((200, 200, 3), np.uint8); a[:, 100:] = 255
    h = nadir_world_to_pixel((0., 0.), 0., 0.05, 200, 200)
    east = np.asarray(aligned_patch(Image.fromarray(a), h, (2.5, 0., math.pi / 2), 2., 8))
    west = np.asarray(aligned_patch(Image.fromarray(a), h, (-2.5, 0., math.pi / 2), 2., 8))
    assert east.min() == 255 and west.max() == 0
    # Facing north, the robot's right is east: right column of the patch straddling x=0 is white.
    mid = np.asarray(aligned_patch(Image.fromarray(a), h, (0., 0., math.pi / 2), 2., 8))
    assert mid[:, -1].min() == 255 and mid[:, 0].max() == 0


def test_patch_inside():
    h = nadir_world_to_pixel((0., 0.), 0., 0.05, 200, 200)  # 10 m x 10 m
    assert patch_inside(h, 200, 200, (0., 0.), 5.)
    assert not patch_inside(h, 200, 200, (3., 0.), 5.)


def test_fuse_footprints_averages_overlaps():
    g = Grid(0, 0, 4, 1, 1.)
    mean, count = fuse_footprints(g, [(1.5, 0.5), (2.5, 0.5)], [1., 3.], 2.)
    # cell centres 0.5,1.5,2.5,3.5; patch A covers 0.5-2.5, patch B covers 1.5-3.5 (|dx|<=1 inclusive)
    assert count.tolist() == [[1, 2, 2, 1]]
    assert np.allclose(mean, [[1., 2., 2., 3.]])
    mean2, _ = fuse_footprints(g, [(0.5, 0.5)], [5.], 0.5)
    assert np.isnan(mean2[0, 2])


def test_dijkstra_detours_around_expensive_band():
    cost = np.full((7, 7), 0.1); cost[3, :6] = 100.  # wall with a gap at column 6
    path, total = dijkstra(cost, (0, 0), (6, 0), 1., distance_weight=0.)
    assert (3, 6) in path and all(cost[p] < 1 for p in path)
    straight = straight_path((0, 0), (6, 0))
    assert path_profile(straight, cost, 1.)['integral'] > total


def test_dijkstra_nan_impassable_and_distance_weight():
    cost = np.full((3, 3), 1.); cost[1, 1] = np.nan
    path, _ = dijkstra(cost, (0, 0), (2, 2), 1., distance_weight=1.)
    assert (1, 1) not in path and len(path) == 4
    with pytest.raises(ValueError):
        dijkstra(np.zeros((3, 3)), (0, 0), (2, 2), 1.)  # zero cost needs a distance term
    with pytest.raises(ValueError):
        dijkstra(cost, (1, 1), (2, 2), 1., 1.)


def test_path_profile_and_fractions():
    vals = np.array([[0., 2., 4.]]); lab = np.array([['a', 'b', 'b']])
    prof = path_profile([(0, 0), (0, 1), (0, 2)], vals, 0.5)
    assert prof['length_m'] == 1.0 and np.isclose(prof['integral'], 0.5 * 1 + 0.5 * 3)
    assert path_label_fractions([(0, 0), (0, 1), (0, 2)], lab, 0.5) == {'a': 0.5, 'b': 0.5}


def _nadir_depth(height_fn, alt=20., w=256, h=144, hfov=90.):
    """Planar depth of a nadir camera at (0,0), yaw 0, over ground whose height is height_fn(E, N).
    Solved per pixel by fixed-point iteration on the ray (planar depth = alt - height)."""
    f = (w / 2) / math.tan(math.radians(hfov) / 2)
    v, u = np.mgrid[0:h, 0:w]
    du, dv = (u + .5 - w / 2) / f, -(v + .5 - h / 2) / f
    d = np.full((h, w), alt)
    for _ in range(30):
        d = alt - height_fn(du * d, dv * d)
    return d


def _bump(e0, n0, peak=2.0, sigma=1.5):
    """Smooth bump: the ray solver in _nadir_depth converges on it (a vertical-walled box makes it oscillate)."""
    return lambda e, n: peak * np.exp(-((e - e0) ** 2 + (n - n0) ** 2) / (2 * sigma ** 2))


def test_depth_heights_slope_is_not_raised_but_a_bump_is():
    b = _bump(6., -3.)
    ground = lambda e, n: 0.05 * e + 0.02 * n + b(e, n)    # 5 % and 2 % slope plus a 2 m bump
    east, north, height, slope = depth_heights(_nadir_depth(ground), (0., 0.), 0., 90.)
    r = np.hypot(east - 6, north + 3)
    assert height[r < 0.3].min() > 1.8
    assert np.abs(height[r > 6]).max() < 0.15


def test_depth_heights_broad_mound_is_ground():
    # a 0.6 m mound wider than the 8 m ground window (sigma 6 m) and a 2 m bush-sized bump: only the bump is
    # raised; the mound stays well under the 0.5 m obstacle threshold (opening theory: ~0.6 (1 - e^-(16/72)) = 0.12)
    ground = lambda e, n: 0.6 * np.exp(-((e + 10) ** 2 + n ** 2) / (2 * 6. ** 2)) + _bump(8., 0., sigma=0.8)(e, n)
    east, north, height, slope = depth_heights(_nadir_depth(ground), (0., 0.), 0., 90.)
    assert np.abs(height[np.hypot(east + 10, north) < 6]).max() < 0.25
    assert height[np.hypot(east - 8, north) < 0.2].min() > 1.7


def test_depth_heights_yaw_places_points_correctly():
    # bump 5 m ahead of the camera in its own frame; with heading east it must land 5 m east of the centre
    east, north, height, slope = depth_heights(_nadir_depth(_bump(0., 5.)), (10., 20.), math.pi / 2, 90.)
    top = height > 1.8
    assert abs(east[top].mean() - 15.) < 0.1 and abs(north[top].mean() - 20.) < 0.1


def test_obstacle_rules_tall_sharp_and_slope():
    # gentle 0.6 m ramp (not steep) at the south image edge, a 0.6 m steep post, a 2 m smooth bump
    post = lambda e, n: np.where((np.abs(e + 6) < .3) & (np.abs(n - 2) < .3), 0.6, 0.)
    ground = lambda e, n: 0.1 * np.clip(-n - 4, 0, None) + post(e, n) + _bump(8., 2.)(e, n)
    east, north, height, slope = depth_heights(_nadir_depth(ground), (0., 0.), 0., 90.)
    g = Grid(-15, -11, 15, 11, 0.5)
    obs, seen = obstacle_cells(g, east, north, height, slope)
    assert obs[g.cell_of((8., 2.))] and obs[g.cell_of((-6., 2.))]
    gx, gy = g.centres()
    assert not obs[gy < -5].any()                      # the ramp is never an obstacle
    assert obs.sum() < 60


def test_combine_frames_and_inflate():
    a, b = np.zeros((4, 4), bool), np.zeros((4, 4), bool)
    sa, sb = np.ones((4, 4), bool), np.zeros((4, 4), bool); sb[:, 2:] = True
    a[0, 0] = a[0, 3] = True; b[1, 3] = True              # (0,3): A says yes, B (sees it) says no
    obs, seen = combine_frames([(a, sa), (b, sb)])
    assert obs[0, 0] and not obs[0, 3] and not obs[1, 3] and seen.all()
    grown = inflate(obs, 0.5, 1.0)
    assert grown[0, 2] and grown[2, 0] and not grown[2, 2] and grown.sum() == 6


def test_grid_cell_roundtrip():
    g = Grid(-5, 10, 5, 20, 0.5)
    assert g.shape == (20, 20)
    r, c = g.cell_of((0.1, 15.2))
    x, y = g.xy_of((r, c))
    assert abs(x - 0.1) <= 0.25 and abs(y - 15.2) <= 0.25

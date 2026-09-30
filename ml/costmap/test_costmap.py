"""Unit tests for ml/costmap/costmap.py on hand-built maps with known answers.

Run: PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -m pytest ml/costmap/test_costmap.py -v
"""
import math

import numpy as np
import pytest
from PIL import Image

from ml.aerial_features.pipeline import aligned_patch
from ml.costmap.costmap import (Grid, dijkstra, fuse_footprints, nadir_world_to_pixel, patch_inside,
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


def test_grid_cell_roundtrip():
    g = Grid(-5, 10, 5, 20, 0.5)
    assert g.shape == (20, 20)
    r, c = g.cell_of((0.1, 15.2))
    x, y = g.xy_of((r, c))
    assert abs(x - 0.1) <= 0.25 and abs(y - 15.2) <= 0.25

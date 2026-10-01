"""Tests of ml/aerial_features/front_bev.py against geometry known in advance.
Run: PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -m pytest ml/aerial_features/tests/test_front_bev.py -q"""
import math

import numpy as np
from PIL import Image

from ml.aerial_features.front_bev import camera_world_to_pixel, quat_wxyz_to_matrix
from ml.aerial_features.pipeline import aligned_patch


def quat_from_ypr(yaw, pitch, roll=0.):
    """AirSim/NED convention: q = Rz(yaw) Ry(pitch) Rx(roll); pitch < 0 = nose down."""
    cy, sy, cp, sp, cr, sr = (math.cos(yaw / 2), math.sin(yaw / 2), math.cos(pitch / 2), math.sin(pitch / 2),
                              math.cos(roll / 2), math.sin(roll / 2))
    return (cr * cp * cy + sr * sp * sy, sr * cp * cy - cr * sp * sy, cr * sp * cy + sr * cp * sy,
            cr * cp * sy - sr * sp * cy)


def px(h, e, n):
    q = h @ [e, n, 1.]
    return q[:2] / q[2], q[2]


def test_rotation_matrix_is_orthonormal():
    r = quat_wxyz_to_matrix(*quat_from_ypr(0.3, -0.2, 0.1))
    assert np.allclose(r @ r.T, np.eye(3)) and math.isclose(np.linalg.det(r), 1.)


def test_optical_axis_meets_ground_at_h_over_tan_pitch():
    h_cam, pitch = 0.8, math.radians(-20)
    hm = camera_world_to_pixel((0., 0., -h_cam), quat_from_ypr(0., pitch), 90., 1280, 720, 0.)
    d = h_cam / math.tan(-pitch)                       # facing north: the point is d m north of the camera
    (u, v), w = px(hm, 0., d)
    assert abs(u - 640) < 1e-6 and abs(v - 360) < 1e-6 and w > 0
    (u2, v2), _ = px(hm, 0.5, d)                       # east = right of a north-facing camera
    assert u2 > 640 and abs(v2 - 360) < 1e-6
    (_, v3), _ = px(hm, 0., d + 2)                     # farther = higher in the image
    assert v3 < 360
    _, w4 = px(hm, 0., -3.)                            # behind the camera
    assert w4 < 0


def test_yaw_east():
    hm = camera_world_to_pixel((10., 20., -1.), quat_from_ypr(math.pi / 2, math.radians(-30)), 90., 1280, 720, 0.)
    d = 1. / math.tan(math.radians(30))
    (u, v), _ = px(hm, 20. + d, 10.)                   # E = 20 + d, N = 10: straight ahead of an east-facing camera
    assert abs(u - 640) < 1e-6 and abs(v - 360) < 1e-6


def test_aligned_patch_through_bev_reads_the_right_ground():
    # Render a synthetic front image of a ground with a white square 3 m ahead (E -0.5..0.5, N 2.5..3.5), black
    # elsewhere, by ray casting through the same camera model; then cut the 1 m patch there: it must be white.
    h_cam, pitch, w, hgt = 0.8, math.radians(-20), 640, 360
    q = quat_from_ypr(0., pitch)
    hm = camera_world_to_pixel((0., 0., -h_cam), q, 90., w, hgt, 0.)
    inv = np.linalg.inv(hm)
    v, u = np.mgrid[0:hgt, 0:w]
    g = inv @ np.stack([u.ravel() + .5, v.ravel() + .5, np.ones(u.size)])
    e, n = g[0] / g[2], g[1] / g[2]
    front = (hm @ np.stack([e, n, np.ones_like(e)]))[2] > 0          # pixels above the horizon map behind the camera
    white = (np.abs(e) < .5) & (np.abs(n - 3) < .5) & front
    img = np.zeros((hgt, w, 3), np.uint8); img.reshape(-1, 3)[white] = 255
    patch = np.asarray(aligned_patch(Image.fromarray(img), hm, (0., 3., math.pi / 2), 0.8, 16))
    assert patch.min() > 250                          # bilinear sampling: 254 at one edge pixel
    side = np.asarray(aligned_patch(Image.fromarray(img), hm, (1.5, 3., math.pi / 2), 0.8, 16))
    assert side.max() < 5

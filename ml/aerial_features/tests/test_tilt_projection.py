"""Tilt-aware drone projection (hercules_import.tilted_world_to_pixel, 2026-10-02 W5). Analytic fixtures only."""
import math

import numpy as np
import pytest
from PIL import Image

from ml.aerial_features.hercules_import import (
    build_images_manifest, convert_pose_table, interpolate_ned_pose, nadir_world_to_pixel,
    quat_wxyz_to_matrix, quat_wxyz_to_yaw_ned, slerp_wxyz, tilt_deg_of, tilted_world_to_pixel, wrap_angle,
)

F = (1280 / 2) / math.tan(math.radians(30))
INTR = {'width': 1280, 'height': 1280, 'fx': F, 'fy': F, 'cx': 640.0, 'cy': 640.0,
        'mount_frd_m': [0.3, -0.2, 0.1], 'mount_rpy_deg': [0.0, -90.0, 0.0]}


def yaw_q(yaw_ned):
    return [math.cos(yaw_ned / 2), 0.0, 0.0, math.sin(yaw_ned / 2)]


def old_level(p_ned, yaw_ned, intr):
    """The default (level) path of build_images_manifest, written out."""
    yaw = wrap_angle(math.pi / 2 - yaw_ned)
    x0, y0, h = p_ned[1], p_ned[0], -p_ned[2]
    f, r, d = intr['mount_frd_m']
    cx = x0 + f * math.cos(yaw) + r * math.sin(yaw)
    cy = y0 + f * math.sin(yaw) - r * math.cos(yaw)
    return np.array(nadir_world_to_pixel(cx, cy, yaw, h - d, intr))


@pytest.mark.parametrize('yaw_ned', [0.0, 0.7, -1.9, math.pi / 2, 3.1, -3.1])
@pytest.mark.parametrize('p_ned', [(0.0, 0.0, -20.0), (-286.3, 41.2, -19.7), (15.0, 4.5, -10.2)])
def test_level_attitude_reproduces_old_homography(yaw_ned, p_ned):
    H, c = tilted_world_to_pixel(np.array(p_ned), yaw_q(yaw_ned), INTR)
    H0 = old_level(p_ned, yaw_ned, INTR)
    assert np.allclose(H, H0, rtol=0, atol=1e-9)
    assert H[2].tolist() == pytest.approx([0.0, 0.0, 1.0], abs=1e-15)


def test_manifest_tilt_option_with_level_poses_equals_default(tmp_path):
    for t in (0.5, 1.5):
        Image.new('RGB', (1280, 1280)).save(tmp_path / f'{t:.6f}.png')
    rows = np.array([[0.0, 10.0, 5.0, -20.0, *yaw_q(0.4)], [1.0, 10.8, 5.3, -20.1, *yaw_q(0.45)],
                     [2.0, 11.6, 5.6, -20.0, *yaw_q(0.5)]])
    poses, heights = convert_pose_table(rows)
    lev = build_images_manifest(tmp_path, poses, heights, INTR, 1.3)
    til = build_images_manifest(tmp_path, poses, heights, INTR, 1.3, projection='tilt', drone_pose_ned=rows)
    for a, b in zip(lev, til):
        assert np.allclose(a['world_to_pixel'], b['world_to_pixel'], rtol=0, atol=1e-6)
        assert np.allclose(a['camera_center_enu_m'], b['camera_center_enu_m'], atol=1e-9)
        assert b['drone_tilt_deg'] == pytest.approx(0.0, abs=1e-6)
        assert 'projection' not in a                      # default entries unchanged


def pitch_q(pitch_rad):
    return [math.cos(pitch_rad / 2), 0.0, math.sin(pitch_rad / 2), 0.0]


def roll_q(roll_rad):
    return [math.cos(roll_rad / 2), math.sin(roll_rad / 2), 0.0, 0.0]


def to_px(H, e, n):
    q = H @ np.array([e, n, 1.0])
    return q[0] / q[2], q[1] / q[2]


@pytest.mark.parametrize('deg', [-7.0, -2.0, 3.0, 8.0])
def test_pitch_moves_the_foot_point_along_image_v(deg):
    intr = dict(INTR, mount_frd_m=[0.0, 0.0, 0.0])
    p = np.array([0.0, 0.0, -20.0])                       # facing north (yaw 0)
    H, _ = tilted_world_to_pixel(p, pitch_q(math.radians(deg)), intr)
    u, v = to_px(H, 0.0, 0.0)                              # ground point straight below the camera
    # nose down (deg < 0): the body-fixed camera looks backward, the foot point moves to the image top (v < cy)
    assert u == pytest.approx(640.0, abs=1e-6)
    assert v == pytest.approx(640.0 + F * math.tan(math.radians(deg)), abs=1e-6)
    # the boresight hits the ground 20*tan(|pitch|) behind (nose down) / ahead (nose up) and maps to the centre
    north = 20.0 * math.tan(math.radians(deg))
    assert to_px(H, 0.0, north) == pytest.approx((640.0, 640.0), abs=1e-6)


@pytest.mark.parametrize('deg', [-6.0, 4.0])
def test_roll_moves_the_foot_point_along_image_u(deg):
    intr = dict(INTR, mount_frd_m=[0.0, 0.0, 0.0])
    H, _ = tilted_world_to_pixel(np.array([0.0, 0.0, -20.0]), roll_q(math.radians(deg)), intr)
    u, v = to_px(H, 0.0, 0.0)
    # right wing down (roll > 0): the camera looks left, the foot point moves right in the image
    assert u == pytest.approx(640.0 + F * math.tan(math.radians(deg)), abs=1e-6)
    assert v == pytest.approx(640.0, abs=1e-6)


def test_ground_height_changes_scale():
    intr = dict(INTR, mount_frd_m=[0.0, 0.0, 0.0])
    H0, _ = tilted_world_to_pixel(np.array([0.0, 0.0, -20.0]), yaw_q(0.0), intr)
    H1, _ = tilted_world_to_pixel(np.array([0.0, 0.0, -20.0]), yaw_q(0.0), intr, ground_z_ned=-1.0)  # ground 1 m up
    assert to_px(H0, 2.0, 0.0)[0] - 640 == pytest.approx(F * 2 / 20)
    assert to_px(H1, 2.0, 0.0)[0] - 640 == pytest.approx(F * 2 / 19)
    with pytest.raises(ValueError):
        tilted_world_to_pixel(np.array([0.0, 0.0, -20.0]), yaw_q(0.0), intr, ground_z_ned=-25.0)


def test_quaternion_matrix_matches_yaw_formula_and_tilt():
    q = np.array([0.95, 0.05, -0.12, 0.27]); q /= np.linalg.norm(q)
    R = quat_wxyz_to_matrix(q)
    assert np.allclose(R @ R.T, np.eye(3), atol=1e-12)
    assert math.atan2(R[1, 0], R[0, 0]) == pytest.approx(quat_wxyz_to_yaw_ned(*q))
    assert tilt_deg_of(pitch_q(math.radians(5))) == pytest.approx(5.0)


def test_slerp_and_interpolation_rules():
    a, b = yaw_q(0.0), yaw_q(1.0)
    assert slerp_wxyz(a, b, 0.0) == pytest.approx(a)
    assert slerp_wxyz(a, b, 1.0) == pytest.approx(b)
    assert quat_wxyz_to_yaw_ned(*slerp_wxyz(a, b, 0.25)) == pytest.approx(0.25)
    assert quat_wxyz_to_yaw_ned(*slerp_wxyz(a, -np.array(b), 0.5)) == pytest.approx(0.5)   # double cover
    rows = np.array([[0.0, 0, 0, -20, *a], [1.0, 1, 0, -20, *b]])
    p, q = interpolate_ned_pose(rows, 0.5, 1.3)
    assert p.tolist() == pytest.approx([0.5, 0.0, -20.0]) and quat_wxyz_to_yaw_ned(*q) == pytest.approx(0.5)
    with pytest.raises(ValueError):
        interpolate_ned_pose(rows, 1.5, 1.3)
    with pytest.raises(ValueError):
        interpolate_ned_pose(rows, 0.5, 0.5)


def test_husky_track_ground_uses_track_height(tmp_path):
    Image.new('RGB', (1280, 1280)).save(tmp_path / '0.500000.png')
    rows = np.array([[0.0, 0.0, 0.0, -20.0, *yaw_q(0.0)], [1.0, 0.0, 0.0, -20.0, *yaw_q(0.0)]])
    husky = np.array([[0.0, -5.0, 0.0, -0.8, 1, 0, 0, 0], [1.0, 0.2, 0.1, -0.8, 1, 0, 0, 0]])   # ground 0.8 m up
    poses, heights = convert_pose_table(rows)
    intr = dict(INTR, mount_frd_m=[0.0, 0.0, 0.0])
    im = build_images_manifest(tmp_path, poses, heights, intr, 1.3, projection='tilt', ground='husky_track',
                               drone_pose_ned=rows, husky_pose_ned=husky)[0]
    assert im['ground_z_up_m'] == pytest.approx(0.8)
    assert im['camera_center_enu_m'][2] == pytest.approx(19.2)
    with pytest.raises(ValueError):
        build_images_manifest(tmp_path, poses, heights, intr, 1.3, projection='tilt')   # no drone table

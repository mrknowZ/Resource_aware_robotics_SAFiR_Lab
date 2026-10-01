"""Bird's-eye view (BEV) of the ground from the robot's front camera, for the paper's UGV branch
(Fortin et al., arXiv 2409.18253, Sec. III-B).

The paper assumes the ground is locally flat, finds the camera-to-robot transform once (chessboard) and corrects
it during motion with the IMU's roll and pitch. Here the simulator gives the camera's full pose for every frame
(ImageResponse.camera_position / camera_orientation, scripts/front_camera_logger.py), so the per-frame transform is
exact; the remaining assumption is the same flat, gravity-aligned ground plane at the height under the robot.

`camera_world_to_pixel` returns the 3x3 homography from ground points (E, N, 1) to image pixels, in the same form as
the drone frames' `world_to_pixel`, so `ml.aerial_features.pipeline.aligned_patch` cuts ground-camera patches with
the same code as drone patches. `build_front_images` makes the per-frame manifest entries.

Frames: world AirSim NED (x = N, y = E, z = down); ground points as ENU (x = E, y = N) like the rest of the
pipeline; camera body x forward (optical axis), y right, z down; pixel u right, v down, square pixels.
"""
import json
import math
from pathlib import Path

import numpy as np


def quat_wxyz_to_matrix(w, x, y, z):
    """Rotation matrix (body -> world) of a unit quaternion."""
    n = math.sqrt(w * w + x * x + y * y + z * z)
    if n < 1e-9:
        raise ValueError('zero quaternion')
    w, x, y, z = w / n, x / n, y / n, z / n
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
                     [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
                     [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])


def camera_world_to_pixel(cam_ned, cam_quat_wxyz, fov_deg, width, height, ground_z_ned):
    """Homography (E, N, 1) -> (u, v, w) for ground points on the horizontal plane z = ground_z_ned (NED)."""
    if not (0 < fov_deg < 180 and width > 1 and height > 1):
        raise ValueError('invalid camera model')
    f = (width / 2) / math.tan(math.radians(fov_deg) / 2)
    cn, ce, cd = cam_ned
    if ground_z_ned - cd <= 0:
        raise ValueError('ground plane must lie below the camera')
    r_cw = quat_wxyz_to_matrix(*cam_quat_wxyz).T                 # world NED -> camera body
    proj = np.array([[width / 2, f, 0.], [height / 2, 0., f], [1., 0., 0.]])   # camera body -> (u w, v w, w)
    plane = np.array([[0., 1., -cn], [1., 0., -ce], [0., 0., ground_z_ned - cd]])  # (E, N, 1) -> X - C in NED
    return proj @ r_cw @ plane


def ground_distance_ahead(world_to_pixel, xy_en, cam_ned):
    """Horizontal distance (m) from the camera to a ground point, and whether it projects in front of the camera."""
    q = world_to_pixel @ np.array([xy_en[0], xy_en[1], 1.0])
    return math.hypot(xy_en[0] - cam_ned[1], xy_en[1] - cam_ned[0]), bool(q[2] > 0)


def build_front_images(capture_dir, ground_offset_m, smooth_s=1.0):
    """Manifest entries for a capture's front-camera frames (front_camera_logger.py output).

    Ground height under the robot = vehicle z (Husky1/pose_world_frame.txt, NED) smoothed by a running median over
    +-smooth_s (so a wheel bouncing on a rock does not move the plane) + ground_offset_m (vehicle origin above the
    ground, measured: results/20261001_bev_vs_drone/WORKLOG.md)."""
    cap = Path(capture_dir)
    info = json.loads((cap / 'Husky1/front_camera_info.json').read_text())
    cam = np.loadtxt(cap / 'Husky1/front_camera_pose.txt', ndmin=2)
    veh = np.loadtxt(cap / 'Husky1/pose_world_frame.txt', ndmin=2)
    out = []
    for row in cam:
        t = float(row[0])
        win = veh[np.abs(veh[:, 0] - t) <= smooth_s]
        if not len(win):
            continue
        ground_z = float(np.median(win[:, 3])) + ground_offset_m
        path = cap / 'Husky1/front_rgb' / f'{t:.6f}.png'
        if not path.exists():
            continue
        h = camera_world_to_pixel(row[1:4], row[4:8], info['fov_deg'], info['width'], info['height'], ground_z)
        out.append({'t': t, 'path': str(path.resolve()), 'image_size_px': [info['width'], info['height']],
                    'world_to_pixel': h.tolist(), 'camera_center_enu_m': [float(row[2]), float(row[1]),
                                                                          float(ground_z - row[3])]})
    return out

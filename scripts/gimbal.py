"""Software gimbal for the drone's nadir camera (E5, 2026-10-03).

Why: camera "3" is fixed to the drone body, so when the drone tilts the image tilts with it and ground patches land
in the wrong place (results/20261002_paper_completion/FINAL_REPORT.md). The camera is stabilised from the client:
before each image, set the camera's orientation RELATIVE to the drone so that its WORLD orientation is nadir with the
drone's yaw (what a 2-axis roll/pitch gimbal does), and log the render-time pose from the ImageResponse.
(Correction 2026-10-03: a `Gimbal` settings block IS applied by the plugin — PIPCamera::setupCameraFromSettings,
PIPCamera.cpp:585 — contrary to the first note here. The client-side gimbal was kept because it needs no settings
change or restart and its result is measured per image. Do not combine the two: with Stabilization > 0,
setCameraPose only stores the rotator and Tick applies it as a WORLD rotation (PIPCamera.cpp:420-435).)

Quaternions are (w, x, y, z) in AirSim NED (x north, y east, z down); body frame x forward, y right, z down.
Pure numpy; no simulator connection (tests: scripts/tests/test_gimbal.py).
"""
import math

import numpy as np

NADIR_PITCH_DEG = -90.0   # camera "3" mount in settings.json: Roll 0, Pitch -90, Yaw 0 (relative to the body)


def qmul(a, b):
    """Hamilton product a * b."""
    aw, ax, ay, az = a
    bw, bx, by, bz = b
    return np.array([aw * bw - ax * bx - ay * by - az * bz,
                     aw * bx + ax * bw + ay * bz - az * by,
                     aw * by - ax * bz + ay * bw + az * bx,
                     aw * bz + ax * by - ay * bx + az * bw])


def qconj(q):
    return np.array([q[0], -q[1], -q[2], -q[3]])


def q_axis(axis, angle_rad):
    """Rotation by angle about the unit axis 'x', 'y' or 'z'."""
    v = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}[axis]
    s = math.sin(angle_rad / 2)
    return np.array([math.cos(angle_rad / 2), v[0] * s, v[1] * s, v[2] * s])


def yaw_of(q):
    """Yaw (rad) of a ZYX (yaw-pitch-roll) attitude quaternion."""
    w, x, y, z = q
    return math.atan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z))


def rotate(q, v):
    """Rotate vector v by unit quaternion q."""
    p = np.r_[0.0, v]
    return qmul(qmul(q, p), qconj(q))[1:]


def nadir_world(yaw_rad, pitch_deg=NADIR_PITCH_DEG):
    """World orientation of a level-mounted nadir camera on a level drone with this yaw."""
    return qmul(q_axis('z', yaw_rad), q_axis('y', math.radians(pitch_deg)))


def gimbal_relative(q_body, pitch_deg=NADIR_PITCH_DEG):
    """Camera orientation RELATIVE to the drone body so that its world orientation is nadir (roll/pitch removed)
    with the drone's yaw: q_rel = conj(q_body) * q_yaw(yaw_body) * q_pitch(-90 deg)."""
    q_body = np.asarray(q_body, float) / np.linalg.norm(q_body)
    q = qmul(qconj(q_body), nadir_world(yaw_of(q_body), pitch_deg))
    return q / np.linalg.norm(q)


def optical_axis_tilt_deg(q_cam_world):
    """Angle (deg) between the camera's optical axis (camera +x) and straight down (NED +z)."""
    q = np.asarray(q_cam_world, float) / np.linalg.norm(q_cam_world)
    ax = rotate(q, np.array([1.0, 0.0, 0.0]))
    return math.degrees(math.acos(max(-1.0, min(1.0, float(ax[2])))))

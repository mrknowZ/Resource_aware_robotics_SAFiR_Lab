"""Convert one HERCULES ``dataset_pipeline`` capture into the inputs
``ml.aerial_features.pipeline.build()`` requires.

This is glue/adaptation code, not a calibration or photogrammetry tool. It reads:

* ``<capture>/<husky_name>/imu.txt`` and ``pose_world_frame.txt`` -- the ground
  vehicle (default ``Husky1``) whose motion supplies the travel-window
  Mz/Momega labels, in the raw HERCULES text format documented in
  ``PythonClient/hero/DATA_COLLECTOR_README.txt`` and produced by
  ``hercules_multi_vehicle_data_collector.py`` + the ``post`` stage of
  ``generate_dataset.py`` (``apply_world_translation_odom.py``).
* ``<capture>/<drone_name>/pose_world_frame.txt`` plus its nadir RGB frames --
  the aerial platform (default ``Drone1``) whose imagery is turned into a
  per-image ``world_to_pixel`` homography.

and writes, into a fresh output directory:

* ``poses.csv`` (``t,x,y,yaw``) and ``imu.csv`` (``t,az,wx,wy``) for the ground
  vehicle, in the ``ENU_m_yaw_rad_z0_plane`` convention
  ``ml.aerial_features.pipeline`` requires.
* ``run_manifest.json`` (schema version 1) listing the drone frames with a
  computed ``world_to_pixel`` homography each, plus
  ``calibration_reference.txt`` / ``pose_reference.txt`` / ``clock_reference.txt``
  provenance notes the manifest points at.
* ``config.json``, a top-level pipeline config with one ``runs`` entry
  pointing at ``run_manifest.json``, ready for
  ``python -m ml.aerial_features.pipeline config.json <dataset_output>``.

No real HERCULES capture has been recorded yet (see docs/plans/HERCULES_PILOT_PLAN.md
and docs/status/M1_M3_EXECUTION.md). This module is exercised only against the
synthetic fixture in ``ml.aerial_features.hercules_fixture`` -- running it does
not by itself produce a research dataset, and none of its "verified" flags
should be trusted for a real capture without the human review described below.

--------------------------------------------------------------------------
DOCUMENTED ASSUMPTIONS (read before pointing this at a real capture)
--------------------------------------------------------------------------

1. Coordinate conversion (NED -> ENU_m_yaw_rad_z0_plane), from
   docs/guides/AI_HERCULES_SETUP_GUIDE.md section 6 ("AirSim NED Coordinate Frame",
   -Z is up) and AirSim's world-NED convention (+X north, +Y east, +Z down):

       x_enu (east)  = y_ned
       y_enu (north) = x_ned
       z_up          = -z_ned              (relative to the world z=0 plane)
       yaw_enu       = wrap(pi/2 - yaw_ned)

   ``yaw_ned`` is extracted from the recorded world->body quaternion with the
   standard planar formula ``atan2(2(qw*qz + qx*qy), 1 - 2(qy^2 + qz^2))``,
   i.e. only the yaw component is used; nonzero roll/pitch in the pose is
   silently ignored (consistent with the pipeline's own z0-plane convention,
   but note this project's chosen HERCULES map,
   ``/Game/Maps/HerculesHillyTerrainDemoV2``, is explicitly NOT flat -- see
   docs/plans/HERCULES_PILOT_PLAN.md and docs/handoffs/AI_HANDOFF_STAGE_REPORT.md. Treating
   world z=0 as a shared ground plane for both the Husky's footprint and the
   drone's altitude-above-ground is a real approximation on that map, not
   boilerplate, and gets worse wherever the terrain relief is large relative
   to the drone's altitude AGL).

2. IMU axis convention (body FRD -> ``base_FLU``), from
   PythonClient/hero/DATA_COLLECTOR_README.txt ("ax,ay,az ... in NED",
   "gx,gy,gz ... in NED", which in context means AirSim's body-frame report,
   X-forward/Y-right/Z-down, not the world-NED frame). Converting FRD to FLU
   (X-forward/Y-left/Z-up) is a 180-degree rotation about the forward (X)
   axis, i.e. Y and Z negate:

       az_flu =  gravity_sign * az_frd     (gravity_sign default -1)
       wx_flu =  gx_frd                    (roll rate, sign unchanged)
       wy_flu = -gy_frd                    (pitch rate, sign flips)

   ``gravity_sign`` defaults to -1 on the assumption that AirSim reports
   approximately -9.81 m/s^2 on the body Z (down) axis for a body at rest,
   so that flipping it gives the "+9.81 upward at rest" convention this
   pipeline's IMU consumers (``ml.terrain_costs.labels`` via
   ``ml.aerial_features.pipeline.window_labels``) and its own fixture
   (``ml.aerial_features.fixture``) assume. THIS HAS NOT BEEN VERIFIED
   against a real recorded HERCULES ``imu.txt`` -- no real capture exists yet.
   Before trusting Mz from a real capture, extract a stationary segment and
   confirm ``mean(az_frd)`` is close to -9.81 (use ``gravity_sign=+1`` if a
   real capture instead shows +9.81 at rest).

3. Nadir camera projection ("planar precomputed homography"), matching the
   adaptation already declared by ``ml.aerial_features.pipeline.build()``'s
   ``adaptations`` list and documented in docs/status/M1_M3_EXECUTION.md
   ("Precomputed projection requires externally validated calibration; this
   does not implement calibration estimation or non-planar mapping."):

   Camera intrinsics come from the ``CaptureSettings`` block of the
   configured nadir camera in
   ``simulation/hercules/uav_husky/config/pilot_leader_follower.json``
   (Drone1 camera key ``"3"``: 1280x1280, 60-degree FOV, mounted at
   Roll=0, Pitch=-90, Yaw=0 relative to the vehicle body -- i.e. boresight
   exactly vertical, image "right" aligned with the vehicle's body-right
   axis and image "down" aligned with the vehicle's body-backward axis; see
   the derivation below). A pinhole focal length is derived from FOV and
   width assuming square pixels (``fx = (W/2) / tan(FOV/2)``, ``fy = fx``);
   this is exact for AirSim's own rendering, not a fitted/measured
   calibration.

   Given (a) the camera boresight is exactly vertical, (b) the world plane
   is z=0 (assumption 1), and (c) the vehicle is in level flight (zero roll
   and pitch, so the mount's Roll=0/Pitch=-90/Yaw=0 offset fully determines
   camera orientation), the depth (distance along the boresight) from the
   camera to every point on the ground plane is exactly the drone's height
   AGL, independent of the point's horizontal offset -- this makes the
   ground-to-pixel map an exact AFFINE transform (not a general projective
   one), which is why the homography below always has a bottom row of
   ``[0, 0, 1]``, same as ``ml.aerial_features.fixture``'s example matrix.
   Nonzero drone roll/pitch (wind, aggressive maneuvering) breaks this
   exactness and is not modeled.

   world_to_pixel homography for a frame with drone position (x0, y0) [ENU
   metres], yaw ``phi`` [ENU radians], height-above-ground ``h`` [metres,
   must be > 0]:

       k = fx / h
       H = [[ k*sin(phi), -k*cos(phi),  cx - k*sin(phi)*x0 + k*cos(phi)*y0 ],
            [-k*cos(phi), -k*sin(phi),  cy + k*cos(phi)*x0 + k*sin(phi)*y0 ],
            [ 0,           0,           1                                  ]]

4. Clock mapping: the HERCULES collector (``hercules_multi_vehicle_data_
   collector.py``) drives every vehicle's IMU/odometry/camera capture off one
   shared ``step``/``t`` loop, so the Husky's pose/IMU timestamps and the
   drone's image timestamps are already on the identical sim-time clock with
   no separate alignment needed -- ``image_clock`` is emitted as
   ``{"scale": 1.0, "offset_s": 0.0}``. This is real evidence for a HERCULES
   capture specifically (unlike an arbitrary sensor rig needing a measured
   clock offset), but still depends on both vehicles' folders coming from the
   *same* ``generate_dataset.py`` run.

Nothing here launches a simulator, touches ``ros2_ws/``, or writes into
``simulation/``.
"""
import argparse
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

from ml.aerial_features.pipeline import interpolate_pose, time_series

COORDINATE_CONVENTION = 'ENU_m_yaw_rad_z0_plane'
DEFAULT_DRONE_IMAGE_SUBDIRS = ('rgb', 'rgb_stereo_left', 'rgb_stereo_right')


def wrap_angle(a):
    return math.atan2(math.sin(a), math.cos(a))


def _read_space_table(path, n_fields, label):
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f'missing {label}: {path}')
    rows = []
    with path.open() as f:
        for lineno, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            parts = line.split()
            if len(parts) < n_fields:
                raise ValueError(f'{path}:{lineno}: expected >= {n_fields} fields, got {len(parts)!r}')
            rows.append([float(x) for x in parts[:n_fields]])
    if not rows:
        raise ValueError(f'{path}: no data rows')
    return time_series(rows, n_fields)


def read_pose_world_frame(path):
    """``t px py pz qw qx qy qz`` -- world-NED metres/quaternion (world->body)."""
    return _read_space_table(path, 8, 'pose_world_frame.txt')


def read_imu_txt(path):
    """``t ax ay az gx gy gz`` -- body-frame (FRD) m/s^2, rad/s."""
    return _read_space_table(path, 7, 'imu.txt')


def quat_wxyz_to_yaw_ned(qw, qx, qy, qz):
    return math.atan2(2.0 * (qw * qz + qx * qy), 1.0 - 2.0 * (qy * qy + qz * qz))


def ned_pose_row_to_enu(row):
    """[t, x_n, y_n, z_n, qw, qx, qy, qz] (world NED) -> (t, x_e, y_e, yaw_e, height_up)."""
    t, xn, yn, zn, qw, qx, qy, qz = row
    yaw_ned = quat_wxyz_to_yaw_ned(qw, qx, qy, qz)
    yaw_enu = wrap_angle(math.pi / 2.0 - yaw_ned)
    return t, yn, xn, yaw_enu, -zn


def convert_pose_table(pose_ned):
    """Nx8 world-NED pose rows -> (poses_xy_yaw Nx4, heights_up Nx2[t,h])."""
    converted = np.array([ned_pose_row_to_enu(row) for row in pose_ned])
    poses_xy_yaw = converted[:, [0, 1, 2, 3]]
    heights = converted[:, [0, 4]]
    return poses_xy_yaw, heights


def convert_imu_table(imu_frd, gravity_sign=-1.0):
    """Nx7 body-FRD imu rows -> Nx4 ``base_FLU`` (t, az, wx, wy). See module docstring
    assumption 2 -- ``gravity_sign`` is the one unverified sign in this conversion."""
    t = imu_frd[:, 0]
    az = gravity_sign * imu_frd[:, 3]
    wx = imu_frd[:, 4]
    wy = -imu_frd[:, 5]
    return np.column_stack([t, az, wx, wy])


def interp_1d(t_arr, v_arr, t, max_gap):
    """Linear interpolation with the same no-extrapolation / bounded-gap discipline as
    ``ml.aerial_features.pipeline.interpolate_pose``, for the scalar height series."""
    if not math.isfinite(t) or t < t_arr[0] or t > t_arr[-1]:
        raise ValueError('height extrapolation forbidden')
    j = int(np.searchsorted(t_arr, t))
    if j < len(t_arr) and t_arr[j] == t:
        return float(v_arr[j])
    if j == 0 or t_arr[j] - t_arr[j - 1] > max_gap:
        raise ValueError('height bracket exceeds maximum gap')
    w = (t - t_arr[j - 1]) / (t_arr[j] - t_arr[j - 1])
    return float(v_arr[j - 1] + w * (v_arr[j] - v_arr[j - 1]))


def load_nadir_camera_intrinsics(pilot_config_path, vehicle, camera_key):
    """Read ``CameraDefaults``/per-camera ``CaptureSettings`` from a HERCULES AirSim
    settings JSON (e.g. simulation/hercules/uav_husky/config/pilot_leader_follower.json)
    and validate the nadir-mount assumption (Roll=0, Pitch=-90, Yaw=0, square sensor)."""
    cfg = json.loads(Path(pilot_config_path).read_text())
    try:
        cam = cfg['Vehicles'][vehicle]['Cameras'][camera_key]
    except KeyError as e:
        raise ValueError(f'{pilot_config_path}: no Vehicles.{vehicle}.Cameras.{camera_key}') from e
    roll, pitch, yaw = cam.get('Roll', 0.0), cam.get('Pitch', 0.0), cam.get('Yaw', 0.0)
    if roll != 0.0 or pitch != -90.0 or yaw != 0.0:
        raise ValueError(
            f'camera {vehicle}/{camera_key} is not the assumed zero-roll/yaw, pitch=-90 '
            f'nadir mount (got Roll={roll}, Pitch={pitch}, Yaw={yaw}); the affine nadir '
            f'homography derivation in this module does not apply')
    caps = cam.get('CaptureSettings') or cfg.get('CameraDefaults', {}).get('CaptureSettings')
    if not caps:
        raise ValueError(f'{pilot_config_path}: no CaptureSettings for {vehicle}/{camera_key}')
    scene = [c for c in caps if c.get('ImageType', 0) == 0]
    if len(scene) != 1:
        raise ValueError('requires exactly one RGB Scene CaptureSettings entry')
    width, height, fov_deg = scene[0]['Width'], scene[0]['Height'], scene[0]['FOV_Degrees']
    if not np.isfinite([width, height, fov_deg]).all() or width < 2 or height < 2 or not 0 < fov_deg < 180:
        raise ValueError('invalid camera dimensions or FOV')
    mount = [float(cam.get(k, 0.0)) for k in ('X', 'Y', 'Z')]
    if not np.isfinite(mount).all():
        raise ValueError('nonfinite camera mount')
    if width != height:
        raise ValueError(
            f'nadir projection assumes a square sensor (fx==fy); got {width}x{height} '
            f'for {vehicle}/{camera_key}')
    fx = (width / 2.0) / math.tan(math.radians(fov_deg) / 2.0)
    return {'width': int(width), 'height': int(height), 'fov_degrees': float(fov_deg),
            'fx': fx, 'fy': fx, 'cx': width / 2.0, 'cy': height / 2.0,
            'mount_frd_m': mount, 'mount_rpy_deg': [float(roll), float(pitch), float(yaw)],
            'source':str(Path(pilot_config_path).resolve()), 'vehicle': vehicle, 'camera_key': camera_key}


def nadir_world_to_pixel(x0, y0, yaw_enu, height_m, intr):
    """Exact affine ground(z=0)-to-pixel map for a level, exactly-nadir camera. See module
    docstring assumption 3 for the derivation."""
    if not math.isfinite(height_m) or height_m <= 0:
        raise ValueError(f'invalid drone height above ground plane: {height_m!r}')
    fx, cx, cy = intr['fx'], intr['cx'], intr['cy']
    k = fx / height_m
    s, c = math.sin(yaw_enu), math.cos(yaw_enu)
    return [[k * s, -k * c, cx - k * s * x0 + k * c * y0],
            [-k * c, -k * s, cy + k * c * x0 + k * s * y0],
            [0.0, 0.0, 1.0]]


# ---------------------------------------------------------------------------
# Tilt-aware projection (opt-in, 2026-10-02, paper-completion W5). The default
# 'level' projection above is unchanged. The simulated drone camera '3' has no
# gimbal in the capture settings (no "Gimbal" block), i.e. it is assumed rigidly
# fixed to the airframe; this was verified on the stored frames with the Husky
# bumper as an independent fiducial (results/20261002_paper_completion/registration/).
# ---------------------------------------------------------------------------
def quat_wxyz_to_matrix(q):
    """Rotation matrix R (body FRD -> world NED) of AirSim's orientation quaternion (w, x, y, z):
    v_world = R @ v_body. Same convention as ``quat_wxyz_to_yaw_ned`` (yaw = atan2(R[1,0], R[0,0]))."""
    w, x, y, z = (float(v) for v in q)
    n = math.sqrt(w * w + x * x + y * y + z * z)
    if not math.isfinite(n) or n < 1e-9:
        raise ValueError(f'invalid quaternion {q!r}')
    w, x, y, z = w / n, x / n, y / n, z / n
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
                     [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
                     [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])


def slerp_wxyz(q0, q1, w):
    """Shortest-arc spherical interpolation between two unit quaternions, 0 <= w <= 1."""
    a, b = np.asarray(q0, float), np.asarray(q1, float)
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
    d = float(np.dot(a, b))
    if d < 0:
        b, d = -b, -d
    if d > 0.9995:
        q = a + w * (b - a)
        return q / np.linalg.norm(q)
    th = math.acos(d)
    return (math.sin((1 - w) * th) * a + math.sin(w * th) * b) / math.sin(th)


def interpolate_ned_pose(pose_ned, t, max_gap):
    """Position (linear) and attitude (slerp) of an Nx8 world-NED pose table at time t, with the
    same no-extrapolation / bounded-bracket rule as ``interpolate_pose``. Returns (p_ned[3], q_wxyz[4])."""
    ts = pose_ned[:, 0]
    if not math.isfinite(t) or t < ts[0] or t > ts[-1]:
        raise ValueError('pose extrapolation forbidden')
    j = int(np.searchsorted(ts, t))
    if j < len(ts) and ts[j] == t:
        return pose_ned[j, 1:4].copy(), pose_ned[j, 4:8].copy()
    if j == 0 or ts[j] - ts[j - 1] > max_gap:
        raise ValueError('pose bracket exceeds maximum gap')
    a, b = pose_ned[j - 1], pose_ned[j]
    w = (t - a[0]) / (b[0] - a[0])
    return a[1:4] + w * (b[1:4] - a[1:4]), slerp_wxyz(a[4:8], b[4:8], w)


def camera_mount_matrix(roll_deg, pitch_deg, yaw_deg):
    """Camera axes (x boresight, y image-right, z image-down) in the body FRD frame for AirSim's
    camera Roll/Pitch/Yaw settings: R_bc = Rz(yaw) Ry(pitch) Rx(roll). Pitch -90 -> boresight =
    body down, image-down = body backward, image-right = body right (assumption 3)."""
    r, p, y = (math.radians(v) for v in (roll_deg, pitch_deg, yaw_deg))
    cr, sr, cp, sp, cy, sy = math.cos(r), math.sin(r), math.cos(p), math.sin(p), math.cos(y), math.sin(y)
    rz = np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]])
    ry = np.array([[cp, 0, sp], [0, 1, 0], [-sp, 0, cp]])
    rx = np.array([[1, 0, 0], [0, cr, -sr], [0, sr, cr]])
    return rz @ ry @ rx


def tilted_world_to_pixel(p_ned, q_wxyz, intr, ground_z_ned=0.0):
    """Ground(plane z_ned = ground_z_ned)-to-pixel homography with the FULL camera pose: drone
    attitude q (body->world) composed with the camera mount (``intr['mount_rpy_deg']``, offset
    ``intr['mount_frd_m']``). Ground points are (x_east, y_north, 1) as for ``nadir_world_to_pixel``.

    Returns (H, camera_centre_ned[3]). H is scaled so that its value at the camera's vertical
    foot point is the camera height above the plane divided by itself (positive depth), which
    makes H for zero roll/pitch equal to the level ``nadir_world_to_pixel`` (bottom row [0,0,1]).
    """
    R = quat_wxyz_to_matrix(q_wxyz)
    rpy = intr.get('mount_rpy_deg', [0.0, -90.0, 0.0])
    M = (R @ camera_mount_matrix(*rpy)).T          # world NED -> camera (x boresight, y right, z down)
    c = np.asarray(p_ned, float) + R @ np.asarray(intr.get('mount_frd_m', [0.0, 0.0, 0.0]), float)
    h = float(ground_z_ned) - c[2]                   # camera height above the plane (NED z down)
    if not math.isfinite(h) or h <= 0:
        raise ValueError(f'invalid camera height above ground plane: {h!r}')
    # ground point (E, N, 1) -> P - C in NED
    A = np.array([[0.0, 1.0, -c[0]], [1.0, 0.0, -c[1]], [0.0, 0.0, h]])
    K = np.array([[intr['cx'], intr['fx'], 0.0], [intr['cy'], 0.0, intr['fy']], [1.0, 0.0, 0.0]])
    H = K @ M @ A
    foot_depth = float(H[2] @ np.array([c[1], c[0], 1.0]))
    if foot_depth <= 0:
        raise ValueError('camera does not look down at the ground plane')
    return H / h, c


def tilt_deg_of(q_wxyz):
    """Angle between body-down and world-down (deg)."""
    R = quat_wxyz_to_matrix(q_wxyz)
    return math.degrees(math.acos(max(-1.0, min(1.0, float(R[2, 2])))))


def local_ground_z_ned(track_ned, point_en):
    """Ground height (NED z) at a horizontal point (east, north) from the ground vehicle's own track:
    z of the nearest track sample (the Husky drives over the imaged ground). Returns (z, distance_m)."""
    d = np.hypot(track_ned[:, 2] - point_en[0], track_ned[:, 1] - point_en[1])
    j = int(np.argmin(d))
    return float(track_ned[j, 3]), float(d[j])


def find_drone_image_dir(drone_dir, override=None):
    if override is not None:
        d = Path(override)
        if not d.is_dir():
            raise FileNotFoundError(f'--drone-image-dir does not exist: {d}')
        return d
    tried = []
    for name in DEFAULT_DRONE_IMAGE_SUBDIRS:
        d = Path(drone_dir) / name
        tried.append(str(d))
        if d.is_dir() and any(d.glob('*.png')):
            return d
    raise FileNotFoundError(
        f'no nadir RGB frames found under {drone_dir}; tried {tried}. Pass --drone-image-dir '
        f'explicitly (the HERCULES collector writes RGB into whichever folder name matches '
        f'the "camera"/"stereo_cameras" argument used at capture time -- see the caveat in '
        f'the generated generate_dataset.py YAML about camera-name mismatches).')


DRONE_PROJECTIONS = ('level', 'tilt')
DRONE_GROUND_MODELS = ('plane', 'husky_track')


def build_images_manifest(drone_image_dir, drone_poses_enu, drone_heights, intr, max_pose_gap_s,
                          skipped=None, height_band=None, projection='level', ground='plane',
                          drone_pose_ned=None, husky_pose_ned=None):
    """``skipped``: if a list, frames with no bracketing drone pose are recorded
    there and left out instead of aborting the whole import (default: raise).

    ``projection``: 'level' (default; assumption 3, unchanged) or 'tilt' (full drone attitude,
    slerp-interpolated at the image time, composed with the camera mount; needs ``drone_pose_ned``).
    ``ground``: 'plane' (default; world z=0) or 'husky_track' (per frame, the plane at the ground
    vehicle's track height nearest the camera boresight's ground point; needs ``husky_pose_ned``)."""
    if projection not in DRONE_PROJECTIONS or ground not in DRONE_GROUND_MODELS:
        raise ValueError(f'unknown drone projection/ground model {projection!r}/{ground!r}')
    exact_level = projection == 'level' and ground == 'plane'
    if not exact_level and drone_pose_ned is None:
        raise ValueError('tilt projection / local ground needs the raw drone NED pose table')
    if ground == 'husky_track' and husky_pose_ned is None:
        raise ValueError("ground='husky_track' needs the ground vehicle's NED pose table")
    images = []
    for path in sorted(Path(drone_image_dir).glob('*.png')):
        try:
            t_img = float(path.stem)
        except ValueError:
            raise ValueError(f'{path}: filename is not a sim-time float (expected "<t:.6f>.png")')
        try:
            x0, y0, yaw = interpolate_pose(drone_poses_enu, t_img, max_pose_gap_s)
            height = interp_1d(drone_heights[:, 0], drone_heights[:, 1], t_img, max_pose_gap_s)
        except ValueError as exc:
            if skipped is None:
                raise
            skipped.append({'path': str(path.resolve()), 't': t_img, 'reason': str(exc)})
            continue
        # Per-frame altitude check: in two 2026-09-24 runs the drone started the
        # capture on the ground and climbed for ~5 s; frames taken then are not
        # 10 m nadir views and must not become patches.
        if height_band is not None and skipped is not None and not (
                height_band[0] <= height <= height_band[1]):
            skipped.append({'path': str(path.resolve()), 't': t_img,
                            'reason': f'drone height {height:.2f} m outside {list(height_band)}'})
            continue
        with Image.open(path) as im:
            size = list(im.size)
        if size != [intr['width'], intr['height']]:
            raise ValueError(f'{path}: image size {size} does not match configured '
                              f"camera CaptureSettings {[intr['width'], intr['height']]}")
        # Body FRD mount: forward follows yaw; right is negative ENU-left;
        # positive down reduces camera height. Valid under the level-flight model.
        extra = {}
        if exact_level:
            forward, right, down = intr.get('mount_frd_m', [0.0, 0.0, 0.0])
            camera_x = x0 + forward * math.cos(yaw) + right * math.sin(yaw)
            camera_y = y0 + forward * math.sin(yaw) - right * math.cos(yaw)
            camera_height = height - down
            homography = nadir_world_to_pixel(camera_x, camera_y, yaw, camera_height, intr)
        else:
            p_ned, q = interpolate_ned_pose(drone_pose_ned, t_img, max_pose_gap_s)
            if projection == 'level':      # yaw only (local-ground decomposition)
                yaw_ned = quat_wxyz_to_yaw_ned(*q)
                q = np.array([math.cos(yaw_ned / 2.0), 0.0, 0.0, math.sin(yaw_ned / 2.0)])
            ground_z = 0.0
            if ground == 'husky_track':
                Rbc = quat_wxyz_to_matrix(q) @ camera_mount_matrix(*intr.get('mount_rpy_deg', [0.0, -90.0, 0.0]))
                b = Rbc[:, 0]
                c = p_ned + quat_wxyz_to_matrix(q) @ np.asarray(intr.get('mount_frd_m', [0.0, 0.0, 0.0]))
                for _ in range(3):         # boresight ground point <-> local track height
                    s_ = (ground_z - c[2]) / b[2]
                    g = c + s_ * b
                    ground_z, ground_dist = local_ground_z_ned(husky_pose_ned, (g[1], g[0]))
                extra.update(ground_z_up_m=-ground_z, ground_track_distance_m=ground_dist)
            H, c = tilted_world_to_pixel(p_ned, q, intr, ground_z_ned=ground_z)
            homography = H.tolist()
            camera_x, camera_y, camera_height = float(c[1]), float(c[0]), float(ground_z - c[2])
            extra.update(projection=projection, ground_model=ground, drone_attitude_wxyz=[float(v) for v in q],
                         drone_tilt_deg=tilt_deg_of(q))
        # Absolute path: pathlib's "/" operator discards a Path's left side when the right
        # side is already absolute, so pipeline.build()'s "(manifest_dir/path).resolve()"
        # resolves this correctly regardless of where run_manifest.json ends up, without
        # needing to copy every source frame next to the manifest.
        images.append({'t': t_img, 'path': str(path.resolve()), 'image_size_px': size,
                        'world_to_pixel': homography,
                        'camera_center_enu_m': [camera_x, camera_y, camera_height], **extra})
    if not images:
        raise ValueError(f'{drone_image_dir}: no *.png frames found')
    return images


PROVENANCE_TEXT = {
    'calibration_reference.txt': (
        "Camera intrinsics for the nadir homography come directly from the configured "
        "AirSim CaptureSettings for {vehicle}/camera '{camera_key}' in\n{source}\n\n"
        "  width={width} height={height} fov_degrees={fov_degrees} -> fx=fy={fx:.4f} px, "
        "cx={cx:.1f} cy={cy:.1f}\nCamera mount FRD metres: {mount_frd_m}\n\n"
        "This is the simulator's own configured/exact pinhole model (no lens distortion is "
        "rendered by AirSim), not an empirically fitted calibration -- there is no checkerboard "
        "or bundle-adjustment procedure behind it. It is only as trustworthy as the CaptureSettings "
        "block itself, and assumes the camera mount is exactly Roll=0/Pitch=-90/Yaw=0 relative to "
        "the vehicle body and the vehicle is in level flight (zero roll/pitch) when each frame was "
        "captured -- see ml.aerial_features.hercules_import's module docstring, assumption 3.\n"
    ),
    'pose_reference.txt': (
        "Ground-vehicle and drone poses come from pose_world_frame.txt, written by "
        "PythonClient/hero/util/apply_world_translation_odom.py during generate_dataset.py's "
        "'post' stage (odom.txt + each vehicle's settings.json spawn X/Y offset). NED->ENU and "
        "quaternion->yaw conversion follow docs/guides/AI_HERCULES_SETUP_GUIDE.md section 6 and "
        "ml.aerial_features.hercules_import's module docstring, assumption 1. The drone's height "
        "above ground assumes the world z=0 plane is the ground the Husky traverses, which is only "
        "exact at the vehicles' shared spawn plane and degrades over terrain relief on the chosen "
        "rough-terrain map (/Game/Maps/HerculesHillyTerrainDemoV2).\n"
    ),
    'clock_reference.txt': (
        "The Husky's pose/IMU timestamps and the drone's image timestamps come from the same "
        "hercules_multi_vehicle_data_collector.py process, which steps every vehicle from one "
        "shared sim-time loop (single 't = step * dt' counter driving all vehicles' IMU/odom/camera "
        "writes each step). image_clock is therefore the identity map (scale=1.0, offset_s=0.0), "
        "not an estimated affine fit -- this holds only when both vehicle folders come from the "
        "same generate_dataset.py run.\n"
    ),
}


def write_provenance_files(output_dir, intr):
    for name, template in PROVENANCE_TEXT.items():
        (Path(output_dir) / name).write_text(template.format(**intr))


def write_csv(path, header, rows):
    with Path(path).open('w') as f:
        f.write(','.join(header) + '\n')
        for row in rows:
            f.write(','.join(f'{v:.9f}' for v in row) + '\n')


def convert(hercules_dir, output_dir, pilot_config_path, husky_name='Husky1', drone_name='Drone1',
            drone_camera_key='3', drone_image_dir=None, gravity_sign=-1.0, max_pose_gap_s=0.2,
            calibration_verified=True, rectified_images=True, clock_mapping_verified=True,
            imu_alignment_verified=True, drone_max_pose_gap_s=None, drone_height_band=None,
            drone_projection='level', drone_ground='plane'):
    # drone_max_pose_gap_s: scripted captures log the drone pose in the same tick
    # as each image (2 Hz), a few ms after it, so drone poses are ~0.5 s apart
    # while the pose AT image time is pinned by the adjacent sample. None keeps
    # the single shared limit.
    hercules_dir, output_dir = Path(hercules_dir), Path(output_dir)
    husky_dir, drone_dir = hercules_dir / husky_name, hercules_dir / drone_name
    output_dir.mkdir(parents=True, exist_ok=False)

    husky_pose_ned = read_pose_world_frame(husky_dir / 'pose_world_frame.txt')
    husky_imu_frd = read_imu_txt(husky_dir / 'imu.txt')
    drone_pose_ned = read_pose_world_frame(drone_dir / 'pose_world_frame.txt')

    husky_poses_enu, _husky_heights = convert_pose_table(husky_pose_ned)
    drone_poses_enu, drone_heights = convert_pose_table(drone_pose_ned)
    husky_imu_flu = convert_imu_table(husky_imu_frd, gravity_sign=gravity_sign)

    # Signed mean, not abs(): the point is to catch a wrong gravity_sign, which flips the
    # sign of az but leaves |az| unchanged, so an abs() check could never detect it.
    az_mean = float(np.mean(husky_imu_flu[:, 1]))
    gravity_warning = None
    if not 5.0 <= az_mean <= 15.0:
        gravity_warning = (
            f'mean(az) after conversion is {az_mean:.2f} m/s^2, not the expected ~+9.81 '
            f'upward-at-rest range; check --gravity-sign against a real stationary segment '
            f'before trusting Mz')

    write_csv(output_dir / 'poses.csv', ['t', 'x', 'y', 'yaw'], husky_poses_enu.tolist())
    write_csv(output_dir / 'imu.csv', ['t', 'az', 'wx', 'wy'], husky_imu_flu.tolist())

    intr = load_nadir_camera_intrinsics(pilot_config_path, drone_name, drone_camera_key)
    image_dir = find_drone_image_dir(drone_dir, override=drone_image_dir)
    skipped = [] if drone_max_pose_gap_s else None
    images = build_images_manifest(image_dir, drone_poses_enu, drone_heights, intr,
                                   drone_max_pose_gap_s or max_pose_gap_s, skipped=skipped,
                                   height_band=drone_height_band, projection=drone_projection,
                                   ground=drone_ground, drone_pose_ned=drone_pose_ned,
                                   husky_pose_ned=husky_pose_ned)
    if skipped is not None:
        (output_dir / 'images_skipped.json').write_text(json.dumps(
            {'drone_max_pose_gap_s': drone_max_pose_gap_s, 'drone_height_band': drone_height_band,
             'skipped': skipped}, indent=2) + '\n')

    write_provenance_files(output_dir, intr)
    if (drone_projection, drone_ground) != ('level', 'plane'):
        with (output_dir / 'calibration_reference.txt').open('a') as f:
            f.write(f"\nOVERRIDE (opt-in, 2026-10-02 W5): drone projection = {drone_projection!r}, ground = "
                    f"{drone_ground!r}. 'tilt' replaces the level-flight assumption with the full drone attitude "
                    f"(slerp of the logged world-NED quaternion at the image time) composed with the camera mount "
                    f"Roll/Pitch/Yaw = {intr['mount_rpy_deg']} (camera rigidly fixed to the airframe: no gimbal in "
                    f"the capture settings); 'husky_track' uses, per frame, the plane at the ground vehicle's "
                    f"track height nearest the boresight ground point. See hercules_import.tilted_world_to_pixel.\n")

    manifest = {
        'schema_version': 1,
        'coordinate_convention': COORDINATE_CONVENTION,
        'imu_units': 'm/s^2,rad/s',
        'imu_axes': 'base_FLU',
        'imu_alignment_verified': bool(imu_alignment_verified),
        'calibration_verified': bool(calibration_verified),
        'rectified_images': bool(rectified_images),
        'clock_mapping_verified': bool(clock_mapping_verified),
        'calibration_reference': 'calibration_reference.txt',
        'pose_reference': 'pose_reference.txt',
        'clock_reference': 'clock_reference.txt',
        'poses_csv': 'poses.csv',
        'imu_csv': 'imu.csv',
        'image_clock': {'scale': 1.0, 'offset_s': 0.0},
        'images': images,
        'source': {
            'hercules_dataset_dir': str(hercules_dir.resolve()),
            'husky_name': husky_name, 'drone_name': drone_name,
            'drone_image_dir': str(image_dir.resolve()),
            'gravity_sign': gravity_sign,
        },
    }
    if (drone_projection, drone_ground) != ('level', 'plane'):   # default manifests stay byte-identical
        manifest['drone_projection'] = {'projection': drone_projection, 'ground': drone_ground}
    (output_dir / 'run_manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    return {'manifest_path': output_dir / 'run_manifest.json', 'gravity_warning': gravity_warning,
            'n_pose_samples': len(husky_poses_enu), 'n_imu_samples': len(husky_imu_flu),
            'n_images': len(images)}


def write_pipeline_config(output_dir, run_id, site_id, split, platform, terrain, domain='synthetic',
                           patch_size_m=2.0, spacing_m=1.0, image_pixels=64, max_pose_gap_s=0.2,
                           max_image_gap_s=0.25, min_speed_m_s=0.3, max_speed_m_s=1.5,
                           max_yaw_rate_rad_s=0.2, label_band_hz=(1.0, 20.0),
                           max_imu_jitter_fraction=0.02, min_imu_samples=32,
                           max_speed_variation_fraction=0.15, smoothing_sigma_points=0.5,
                           min_image_lead_s=2.0, max_image_lead_s=12.0,
                           min_robot_clearance_m=3.5):
    if domain not in {'real', 'synthetic'}:
        raise ValueError("domain must be 'real' or 'synthetic' for an actual HERCULES import "
                          "('fixture' is reserved for ml.aerial_features.fixture output)")
    cfg = {
        'schema_version': 1, 'patch_size_m': patch_size_m, 'spacing_m': spacing_m,
        'image_pixels': image_pixels, 'max_pose_gap_s': max_pose_gap_s,
        'max_image_gap_s': max_image_gap_s, 'min_speed_m_s': min_speed_m_s,
        'max_speed_m_s': max_speed_m_s, 'max_yaw_rate_rad_s': max_yaw_rate_rad_s,
        'label_band_hz': list(label_band_hz), 'max_imu_jitter_fraction': max_imu_jitter_fraction,
        'min_imu_samples': min_imu_samples, 'max_speed_variation_fraction': max_speed_variation_fraction,
        'smoothing_sigma_points': smoothing_sigma_points,
        # The aerial view must PRECEDE the label: at the label instant the robot
        # sits on the patch. Clearance is centre-to-centre; 3.5 m was the smallest
        # value at which no patch in the 9-run rebuild contained any part of the
        # robot (1.5 m and 2.5 m still clipped corners -- it is a tall object, so
        # its image footprint exceeds its ground footprint).
        'min_image_lead_s': min_image_lead_s, 'max_image_lead_s': max_image_lead_s,
        'min_robot_clearance_m': min_robot_clearance_m,
        'runs': [{'run_id': run_id, 'site_id': site_id, 'domain': domain, 'split': split,
                  'platform': platform, 'terrain': terrain, 'manifest': 'run_manifest.json'}],
    }
    path = Path(output_dir) / 'config.json'
    path.write_text(json.dumps(cfg, indent=2) + '\n')
    return path


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('hercules_dir', type=Path, help='HERCULES dataset_pipeline output dir, e.g. <output_root>/<sequence>')
    p.add_argument('output_dir', type=Path, help='fresh directory to write poses.csv/imu.csv/manifest/config into')
    p.add_argument('--pilot-config', type=Path,
                   default=Path('simulation/hercules/uav_husky/config/pilot_leader_follower.json'),
                   help='AirSim settings JSON with the nadir camera CaptureSettings')
    p.add_argument('--husky-name', default='Husky1')
    p.add_argument('--drone-name', default='Drone1')
    p.add_argument('--drone-camera-key', default='3')
    p.add_argument('--drone-image-dir', type=Path, default=None,
                   help='override auto-detected rgb/rgb_stereo_left/rgb_stereo_right search')
    p.add_argument('--gravity-sign', type=float, choices=[1.0, -1.0], default=-1.0,
                   help='sign applied to raw az before use; see module docstring assumption 2')
    p.add_argument('--max-pose-gap-s', type=float, default=0.2)
    p.add_argument('--run-id', required=True)
    p.add_argument('--site-id', required=True)
    p.add_argument('--split', required=True, choices=['train', 'val', 'test'])
    p.add_argument('--platform', default='CPHusky')
    p.add_argument('--terrain', default='hercules_hilly_terrain_demo_v2')
    p.add_argument('--domain', default='synthetic', choices=['real', 'synthetic'])
    p.add_argument('--patch-size-m', type=float, default=2.0)
    p.add_argument('--spacing-m', type=float, default=1.0)
    p.add_argument('--image-pixels', type=int, default=64)
    p.add_argument('--max-image-gap-s', type=float, default=0.25)
    p.add_argument('--min-speed-m-s', type=float, default=0.3)
    p.add_argument('--max-speed-m-s', type=float, default=1.5)
    p.add_argument('--max-yaw-rate-rad-s', type=float, default=0.2)
    p.add_argument('--label-band-hz', type=float, nargs=2, default=(1.0, 20.0))
    p.add_argument('--no-calibration-verified', dest='calibration_verified', action='store_false')
    p.add_argument('--no-rectified-images', dest='rectified_images', action='store_false')
    p.add_argument('--no-clock-mapping-verified', dest='clock_mapping_verified', action='store_false')
    p.add_argument('--no-imu-alignment-verified', dest='imu_alignment_verified', action='store_false')
    args = p.parse_args()

    result = convert(args.hercules_dir, args.output_dir, args.pilot_config,
                      husky_name=args.husky_name, drone_name=args.drone_name,
                      drone_camera_key=args.drone_camera_key, drone_image_dir=args.drone_image_dir,
                      gravity_sign=args.gravity_sign, max_pose_gap_s=args.max_pose_gap_s,
                      calibration_verified=args.calibration_verified,
                      rectified_images=args.rectified_images,
                      clock_mapping_verified=args.clock_mapping_verified,
                      imu_alignment_verified=args.imu_alignment_verified)
    config_path = write_pipeline_config(
        args.output_dir, args.run_id, args.site_id, args.split, args.platform, args.terrain,
        domain=args.domain, patch_size_m=args.patch_size_m, spacing_m=args.spacing_m,
        image_pixels=args.image_pixels, max_pose_gap_s=args.max_pose_gap_s,
        max_image_gap_s=args.max_image_gap_s, min_speed_m_s=args.min_speed_m_s,
        max_speed_m_s=args.max_speed_m_s, max_yaw_rate_rad_s=args.max_yaw_rate_rad_s,
        label_band_hz=tuple(args.label_band_hz))

    print(json.dumps({'converted': {k: v for k, v in result.items() if k != 'manifest_path'},
                       'manifest': str(result['manifest_path']), 'config': str(config_path)}, indent=2))
    if result['gravity_warning']:
        print(f'WARNING: {result["gravity_warning"]}')
    print(f'Next: python -m ml.aerial_features.pipeline {config_path} <dataset_output_dir>')


if __name__ == '__main__':
    main()

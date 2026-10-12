#!/usr/bin/env python3
"""D435 mount (height, pitch, roll, forward offset) from front-camera images of a chessboard lying flat on the ground.

Paper (Fortin et al. §III-B): camera-to-robot extrinsics from a chessboard on flat ground in front of the robot.
Board: config/field/camera/chessboard/chessboard_A3_9x6_40mm.pdf (8 x 5 inner corners, 40 mm) or the A4 one
(7 x 4 inner corners, 28 mm). Protocol: docs/field/CHESSBOARD_CAMERA_MOUNT_PROTOCOL.md.

Method: OpenCV finds the inner corners (sub-pixel); solvePnP with the D435 intrinsics (camera_info K, distortion) gives
the board pose. The board lies on the ground the robot stands on, so the camera centre's distance to the board plane is
the camera height (+ board thickness), and the optical axis / image x-axis against the plane give pitch and roll in the
convention of scripts/field/front_camera_model.py (pitch > 0 = tilted DOWN; roll > 0 = right side down). The forward
offset needs the tape distance from the robot centre (midpoint between the axles) to the board centre, along the robot's
heading (--robot-centre-to-board-m). Several images → median and spread.
Writes a calibration JSON (schema jackal_d435_mount/v1, status "measured") and an image with the detected corners.
Usage: camera_mount_from_chessboard.py --images IMG [IMG ...] --out JSON [--pattern 8x5 --square-mm 40]
       [--camera-info TABLE.csv.gz] [--board-thickness-mm 0] [--robot-centre-to-board-m D]
       camera_mount_from_chessboard.py --selftest
"""
import argparse
import json
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(Path(__file__).resolve().parent))
import front_camera_model as FCM  # noqa: E402
from build_outdoor_patch_labels import read_table  # noqa: E402

DEFAULT_INFO = ROOT / 'datasets/field/20261007_jackal_outdoor_s3/20261007T212358Z_j100_0751_s3_clean_v1/tables/sensors__camera_0__color__camera_info.csv.gz'


def intrinsics(path):
    i = read_table(path); K = np.array([[i['k.0'][0], 0, i['k.2'][0]], [0, i['k.4'][0], i['k.5'][0]], [0, 0, 1.0]])
    D = np.array([i.get(f'd.{k}', [0])[0] for k in range(5)], float); return K, np.nan_to_num(D)


def mount_from_corners(img_pts, cols, rows, sq_m, K, D, thick_m=0.0):
    """img_pts (N,2) in OpenCV order → dict(height_m, pitch_deg, roll_deg, cam_to_board_m, reproj_px)."""
    obj = np.array([[c * sq_m, r * sq_m, 0.0] for r in range(rows) for c in range(cols)], np.float32)
    ok, rv, tv = cv2.solvePnP(obj, img_pts.astype(np.float32), K, D, flags=cv2.SOLVEPNP_ITERATIVE)
    R, _ = cv2.Rodrigues(rv); C = (-R.T @ tv).ravel()                  # camera centre in board coordinates
    up = np.array([0, 0, 1.0]) * np.sign(C[2])                          # board normal pointing to the camera = up
    z_c = R.T @ np.array([0, 0, 1.0]); x_c = R.T @ np.array([1.0, 0, 0])  # optical axis, image right, in board coordinates
    pitch = np.degrees(np.arcsin(-z_c @ up))                            # > 0 = looking down
    roll = -np.degrees(np.arcsin(x_c @ up))                             # > 0 = right side down
    centre = np.array([(cols - 1) * sq_m / 2, (rows - 1) * sq_m / 2, 0]); horiz = (centre - C) - ((centre - C) @ up) * up
    fwd = z_c - (z_c @ up) * up; fwd /= np.linalg.norm(fwd)
    rp, _ = cv2.projectPoints(obj, rv, tv, K, D)
    return dict(height_m=float(abs(C[2]) + thick_m), pitch_deg=float(pitch), roll_deg=float(roll), cam_to_board_m=float(horiz @ fwd),
                reproj_px=float(np.sqrt(np.mean(np.sum((rp.reshape(-1, 2) - img_pts) ** 2, 1)))))


def mount_from_upright_board(img_pts, cols, rows, sq_m, K, D, low_row_height_m):
    """Board standing VERTICAL (checked with a level), long side horizontal. low_row_height_m = height of the LOWEST row of
    inner corners above the ground (tape). Returns the same dict as mount_from_corners; cam_to_board_m = horizontal
    distance from the lens to the board face."""
    obj = np.array([[c * sq_m, r * sq_m, 0.0] for r in range(rows) for c in range(cols)], np.float32)
    ok, rv, tv = cv2.solvePnP(obj, img_pts.astype(np.float32), K, D, flags=cv2.SOLVEPNP_ITERATIVE)
    R, _ = cv2.Rodrigues(rv); C = (-R.T @ tv).ravel()
    v_first, v_last = img_pts[:cols, 1].mean(), img_pts[-cols:, 1].mean()     # image rows of the first / last corner row
    up = np.array([0, -1.0, 0]) if v_last > v_first else np.array([0, 1.0, 0])  # board y grows downward in the image -> up = -y
    low = obj[-cols:] if v_last > v_first else obj[:cols]                     # lowest corner row (largest image v)
    height = low_row_height_m + float((C - low.mean(0)) @ up)
    z_c = R.T @ np.array([0, 0, 1.0]); x_c = R.T @ np.array([1.0, 0, 0])
    pitch = np.degrees(np.arcsin(-z_c @ up)); roll = -np.degrees(np.arcsin(x_c @ up))
    rp, _ = cv2.projectPoints(obj, rv, tv, K, D)
    return dict(height_m=height, pitch_deg=float(pitch), roll_deg=float(roll), cam_to_board_m=float(abs(C[2])),
                reproj_px=float(np.sqrt(np.mean(np.sum((rp.reshape(-1, 2) - img_pts) ** 2, 1)))))


def selftest():
    """Synthetic board on the ground seen through front_camera_model with a known mount → recovered values."""
    K, D = intrinsics(DEFAULT_INFO); D = np.zeros(5)
    truth = dict(height_m=0.452, forward_offset_m=0.20, lateral_offset_m=0.0, mount_pitch_deg=-3.7, mount_roll_deg=-0.85, mount_yaw_deg=0.0)
    Rc, C = FCM.camera_pose(truth, 0, 0, 0, 0, 0); cols, rows, sq = 8, 5, 0.04
    for dist in (1.0, 1.5, 2.0):
        G = np.array([[dist + r * sq - (rows - 1) * sq / 2, -(c * sq - (cols - 1) * sq / 2), 0] for r in range(rows) for c in range(cols)])
        uv, z = FCM.project(K, Rc, C, G); uv += np.random.default_rng(0).normal(0, 0.3, uv.shape)   # 0.3 px corner noise
        m = mount_from_corners(uv, cols, rows, sq, K, D)
        print(f"board centre {dist} m ahead of robot centre: height {m['height_m']:.4f} (true 0.452), pitch {m['pitch_deg']:+.2f} (true -3.70), "
              f"roll {m['roll_deg']:+.2f} (true -0.85), forward offset {dist - m['cam_to_board_m']:.3f} (true 0.200), reproj {m['reproj_px']:.2f} px")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--images', nargs='+'); ap.add_argument('--out'); ap.add_argument('--pattern', default='8x5'); ap.add_argument('--square-mm', type=float, default=40.0)
    ap.add_argument('--camera-info', default=str(DEFAULT_INFO)); ap.add_argument('--board-thickness-mm', type=float, default=0.0)
    ap.add_argument('--robot-centre-to-board-m', type=float, default=None); ap.add_argument('--selftest', action='store_true')
    ap.add_argument('--upright-low-row-m', type=float, default=None,
                    help='UPRIGHT board (recommended on the Jackal): height of the lowest inner-corner row above the ground (m)')
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    cols, rows = map(int, a.pattern.lower().split('x')); K, D = intrinsics(a.camera_info); res = []
    for p in a.images:
        img = cv2.imread(p); g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        ok, corners = cv2.findChessboardCornersSB(g, (cols, rows), flags=cv2.CALIB_CB_EXHAUSTIVE | cv2.CALIB_CB_ACCURACY)
        if not ok:
            print(f'{p}: board NOT found (whole board visible? flat? in focus?)'); continue
        if a.upright_low_row_m is not None:
            m = mount_from_upright_board(corners.reshape(-1, 2), cols, rows, a.square_mm / 1000, K, D, a.upright_low_row_m)
        else:
            m = mount_from_corners(corners.reshape(-1, 2), cols, rows, a.square_mm / 1000, K, D, a.board_thickness_mm / 1000)
        m['image'] = p; res.append(m)
        cv2.drawChessboardCorners(img, (cols, rows), corners, ok); cv2.imwrite(str(Path(a.out).with_suffix('')) + f'_{Path(p).stem}_corners.jpg', img)
        print(f"{p}: height {m['height_m']:.3f} m, pitch {m['pitch_deg']:+.2f}°, roll {m['roll_deg']:+.2f}°, camera→board {m['cam_to_board_m']:.3f} m, reprojection {m['reproj_px']:.2f} px")
    if not res:
        raise SystemExit('no image with a detected board')
    med = {k: float(np.median([r[k] for r in res])) for k in ('height_m', 'pitch_deg', 'roll_deg', 'cam_to_board_m')}
    spr = {k: float(np.std([r[k] for r in res])) for k in med}
    fo = (a.robot_centre_to_board_m - med['cam_to_board_m']) if a.robot_centre_to_board_m is not None else None
    out = dict(schema='jackal_d435_mount/v1', robot='j100_0751', camera='camera_0 colour (D435)', status='measured',
               values=dict(height_m=round(med['height_m'], 4), forward_offset_m=round(fo, 3) if fo is not None else 0.20, lateral_offset_m=0.0,
                           mount_pitch_deg=round(med['pitch_deg'], 2), mount_roll_deg=round(med['roll_deg'], 2), mount_yaw_deg=0.0),
               uncertainty=dict(height_m=round(spr['height_m'], 4), mount_pitch_deg=round(spr['pitch_deg'], 2), mount_roll_deg=round(spr['roll_deg'], 2)),
               provenance=dict(method=('UPRIGHT chessboard, levelled' if a.upright_low_row_m is not None else 'chessboard flat on the ground') + ', solvePnP (camera_mount_from_chessboard.py)', images=[r['image'] for r in res],
                               pattern=a.pattern, square_mm=a.square_mm, board_thickness_mm=a.board_thickness_mm,
                               notes=('forward offset from the tape distance robot centre → board (face if upright, centre if flat)' if fo is not None else 'forward offset NOT measured (kept 0.20 m)')
                               + '; yaw assumed 0 (board edges aligned with the robot)'))
    json.dump(out, open(a.out, 'w'), indent=1); print(json.dumps(out['values'], indent=1))


if __name__ == '__main__':
    main()

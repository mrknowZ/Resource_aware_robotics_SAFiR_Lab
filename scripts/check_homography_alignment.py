#!/usr/bin/env python
"""Ground-truth test of the aerial patch homography, using the Husky as a fiducial.

WHY THIS EXISTS
---------------
``ml.aerial_features`` pairs an IMU-derived roughness label, measured under the
Husky's wheels, with an aerial patch sampled from the drone's nadir frame. Every
downstream result assumes the patch is centred where the label came from. Nothing
verified that end to end.

The Husky is an ideal fiducial: results/20260921_aerial_imagery_has_no_signal
measured its mesh at Laplacian variance 1.03e-02 against 2-8e-06 for the Cesium
ground beside it -- 2196x sharper -- so it is trivially separable in a frame, and
its world position is known exactly over RPC.

THE TWO CONVENTIONS COMPARED
----------------------------
``simGetVehiclePose`` is PER-VEHICLE-ORIGIN (PawnSimApi::getPose -> toLocalNed,
NedTransform.cpp:15-19): each vehicle's pose is measured from its OWN spawn
point. With Husky1 at spawn (X=0, Z=0) and Drone1 at (X=3, Z=-1.0), the drone's
logged x is 3.0 m short and its logged z 1.0 m short of the Husky's frame.

  pipeline  -- what ml.aerial_features actually does today: both vehicles' logged
               x/y used as one frame, and drone height taken as
               ``ground_ned_z - z_drone`` after import_scripted_capture.py
               subtracts a single constant from both vehicles' pz.
  corrected -- the drone's spawn offsets added back, putting both vehicles in the
               shared global frame that simGetObjectPose reports.

If the pipeline convention is sound, its predicted pixel lands on the Husky. If
the corrected one does instead, the offsets are a real, uncorrected bug and the
measured gap between them is its size.

Read-only with --once: it reads poses and grabs a frame, and commands nothing.
"""

if __package__:
    from .field.output_safety import guard_outputs, add_overwrite_argument
else:
    from field.output_safety import guard_outputs, add_overwrite_argument
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.append('/home/holetown/hercules_ws/HERCULES54/PythonClient')

import hercules_cosysairsim as airsim  # noqa: E402

from ml.aerial_features.hercules_import import (  # noqa: E402
    load_nadir_camera_intrinsics, nadir_world_to_pixel, quat_wxyz_to_yaw_ned,
    wrap_angle)

SETTINGS = Path.home() / 'Documents' / 'AirSim' / 'settings.json'
PILOT_CFG = REPO / 'simulation/hercules/uav_husky/config/pilot_leader_follower.json'


def spawn_offsets(path=SETTINGS):
    """Per-vehicle spawn translation in NED metres, as AirSim applies it."""
    veh = json.loads(Path(path).read_text())['Vehicles']
    out = {}
    for name in ('Husky1', 'Drone1'):
        v = veh.get(name, {})
        out[name] = np.array([float(v.get('X', 0.0)), float(v.get('Y', 0.0)),
                              float(v.get('Z', 0.0))])
    return out


def read_state(car, drone):
    """Vehicle-local NED pose of both vehicles, plus the drone's full attitude."""
    h = car.simGetVehiclePose('Husky1')
    d = drone.simGetVehiclePose('Drone1')
    hq, dq = h.orientation, d.orientation
    return {
        'husky_ned': np.array([h.position.x_val, h.position.y_val, h.position.z_val]),
        'drone_ned': np.array([d.position.x_val, d.position.y_val, d.position.z_val]),
        'husky_quat': (hq.w_val, hq.x_val, hq.y_val, hq.z_val),
        'drone_quat': (dq.w_val, dq.x_val, dq.y_val, dq.z_val),
    }


def drone_tilt_deg(qw, qx, qy, qz):
    """Angle between the drone's body-down axis and world-down, in degrees.

    This is exactly the quantity the nadir homography assumes is zero (see
    hercules_import assumption 3); it is not decomposed into roll and pitch
    because only the total boresight deviation displaces the image.
    """
    return math.degrees(math.acos(max(-1.0, min(1.0, 1.0 - 2.0 * (qx * qx + qy * qy)))))


def project(husky_ned, drone_ned, drone_quat, ground_z, intr):
    """Pixel where the Husky's origin should appear, given a choice of frames.

    ``ground_z`` is the assumed ground plane in the same NED frame as the inputs.
    Mirrors hercules_import.ned_pose_row_to_enu: x_enu = y_ned, y_enu = x_ned,
    yaw_enu = pi/2 - yaw_ned, height = -z once the plane is at z=0.
    """
    height = ground_z - drone_ned[2]
    if height <= 0:
        raise ValueError(f'non-positive drone height above plane: {height:.3f} m')
    yaw_enu = wrap_angle(math.pi / 2.0 - quat_wxyz_to_yaw_ned(*drone_quat))
    h = np.array(nadir_world_to_pixel(drone_ned[1], drone_ned[0], yaw_enu, height, intr))
    q = h @ np.array([husky_ned[1], husky_ned[0], 1.0])
    return np.array([q[0] / q[2], q[1] / q[2]]), height


def laplacian_energy(rgb, win=17):
    """Local sharpness map. The fiducial is the only sharp thing in the scene.

    Box-filtered via an integral image rather than scipy, which is not installed
    in herculesvenv (the only interpreter with msgpackrpc).
    """
    g = rgb.astype(np.float64).mean(axis=2)
    lap = np.zeros_like(g)
    lap[1:-1, 1:-1] = (4 * g[1:-1, 1:-1] - g[:-2, 1:-1] - g[2:, 1:-1]
                       - g[1:-1, :-2] - g[1:-1, 2:])
    sq = lap * lap
    ii = np.pad(sq, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    r = win // 2
    H, W = g.shape
    ys, xs = np.arange(H), np.arange(W)
    y0 = np.clip(ys - r, 0, H); y1 = np.clip(ys + r + 1, 0, H)
    x0 = np.clip(xs - r, 0, W); x1 = np.clip(xs + r + 1, 0, W)
    A = ii[np.ix_(y1, x1)] - ii[np.ix_(y0, x1)] - ii[np.ix_(y1, x0)] + ii[np.ix_(y0, x0)]
    area = np.outer(y1 - y0, x1 - x0)
    return A / area


def detect_fiducial(rgb, rel_thresh=0.25, min_px=40):
    """Locate the Husky as the dominant sharp blob; return centroid, extent, margin.

    ``margin`` is peak energy over the image median -- the separation the §6.3
    control measured at ~3 orders of magnitude. A low margin means nothing sharp
    is in frame, which is itself an informative answer.
    """
    e = laplacian_energy(rgb)
    peak = float(e.max())
    med = float(np.median(e))
    margin = peak / med if med > 0 else float('inf')
    mask = e >= rel_thresh * peak
    if mask.sum() < min_px:
        return None, {'peak': peak, 'median': med, 'margin': margin, 'n_px': int(mask.sum())}
    # Keep only the blob containing the peak: grow from the peak through the mask.
    py, px = np.unravel_index(int(np.argmax(e)), e.shape)
    sel = np.zeros_like(mask)
    sel[py, px] = True
    while True:
        grown = sel.copy()
        grown[1:, :] |= sel[:-1, :]; grown[:-1, :] |= sel[1:, :]
        grown[:, 1:] |= sel[:, :-1]; grown[:, :-1] |= sel[:, 1:]
        grown &= mask
        if grown.sum() == sel.sum():
            break
        sel = grown
    ys, xs = np.nonzero(sel)
    w = e[ys, xs]
    cx, cy = float((xs * w).sum() / w.sum()), float((ys * w).sum() / w.sum())
    return np.array([cx, cy]), {
        'peak': peak, 'median': med, 'margin': margin, 'n_px': int(sel.sum()),
        'bbox': [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
        'extent_px': [int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)],
    }


def _stamp(a, xy, size, color, thickness=3):
    """Draw a crosshair, clipped to the frame, without pulling in a draw library."""
    H, W = a.shape[:2]
    x, y = int(round(xy[0])), int(round(xy[1]))
    for d in range(-size, size + 1):
        for t in range(-thickness, thickness + 1):
            for yy, xx in ((y + t, x + d), (y + d, x + t)):
                if 0 <= yy < H and 0 <= xx < W:
                    a[yy, xx] = color
    return a


def annotate(rgb, marks, path):
    a = np.array(rgb, copy=True)
    for xy, color in marks:
        if xy is not None:
            a = _stamp(a, xy, 34, color)
    Image.fromarray(a).save(path)


def grab(drone):
    r = drone.simGetImages(
        [airsim.ImageRequest('3', airsim.ImageType.Scene, False, True)],
        vehicle_name='Drone1')
    if not r or r[0].width == 0:
        raise RuntimeError('empty image response from Drone1 camera "3"')
    return np.asarray(Image.open(__import__('io').BytesIO(
        bytes(r[0].image_data_uint8))).convert('RGB'))


def goto_lead(car, drone, offs, lead_m, agl_m, settle_s=6.0, timeout_s=40.0):
    """Station the drone ``lead_m`` ahead of the Husky IN THE GLOBAL FRAME.

    AirSim commands, like simGetVehiclePose, are in the drone's own local frame,
    so the spawn offset is subtracted from the global target to get the command.
    At lead 0 the Husky sits exactly at nadir, where ground-plane error and
    airframe tilt both vanish -- the one geometry at which any residual offset
    must be an unmodeled bug.

    Never .join() the async: a ground-locked drone never arrives and join blocks
    forever (it killed a 300 s capture on 2026-09-19). Poll with a timeout.
    """
    import time
    h = car.simGetVehiclePose('Husky1')
    hq = h.orientation
    yaw = quat_wxyz_to_yaw_ned(hq.w_val, hq.x_val, hq.y_val, hq.z_val)
    gx = h.position.x_val + lead_m * math.cos(yaw)
    gy = h.position.y_val + lead_m * math.sin(yaw)
    tx, ty = gx - offs['Drone1'][0], gy - offs['Drone1'][1]
    tz = h.position.z_val + (offs['Husky1'][2] - offs['Drone1'][2]) - agl_m

    drone.enableApiControl(True, 'Drone1')
    drone.armDisarm(True, 'Drone1')
    # Explicit YawMode(False, ...): without it the drone inherits a saturated
    # yaw-rate command and spins at -4 rad/s (documented in drone_follow.py).
    ymode = airsim.YawMode(False, math.degrees(yaw))
    drone.moveToPositionAsync(tx, ty, tz, 3.0, yaw_mode=ymode, vehicle_name='Drone1')
    t0 = time.time()
    while time.time() - t0 < timeout_s:
        p = drone.simGetVehiclePose('Drone1').position
        if math.dist((p.x_val, p.y_val, p.z_val), (tx, ty, tz)) < 0.25:
            break
        time.sleep(0.5)
    # Hold station and let the airframe level out before the frame is grabbed;
    # the altitude sweep used the same 6 s settle.
    drone.moveByVelocityZAsync(0, 0, tz, settle_s, yaw_mode=ymode,
                               vehicle_name='Drone1')
    time.sleep(settle_s)
    p = drone.simGetVehiclePose('Drone1').position
    return {'target_local': [tx, ty, tz],
            'reached_local': [p.x_val, p.y_val, p.z_val],
            'position_error_m': math.dist((p.x_val, p.y_val, p.z_val), (tx, ty, tz))}


def measure(car, drone, intr, offs, out_dir, tag):
    """One fiducial measurement at the current geometry. Commands nothing."""
    st = read_state(car, drone)
    hn, dn = st['husky_ned'], st['drone_ned']
    rgb = grab(drone)

    # Pipeline: both vehicles' logged poses treated as one frame, plane at the
    # Husky's logged z (which is what metadata.json's ground_ned_z records).
    px_pipe, h_pipe = project(hn, dn, st['drone_quat'], hn[2], intr)
    # Corrected: spawn offsets added back, putting both in the global frame.
    hn_g, dn_g = hn + offs['Husky1'], dn + offs['Drone1']
    px_corr, h_corr = project(hn_g, dn_g, st['drone_quat'], hn_g[2], intr)

    det, info = detect_fiducial(rgb)
    tilt = drone_tilt_deg(*st['drone_quat'])
    mpp_pipe, mpp_corr = h_pipe / intr['fx'], h_corr / intr['fx']

    rec = {
        'tag': tag,
        'husky_ned_local': hn.tolist(), 'drone_ned_local': dn.tolist(),
        'drone_ned_global': dn_g.tolist(),
        'lead_pipeline_m': float(np.hypot(*(hn[:2] - dn[:2]))),
        'lead_corrected_m': float(np.hypot(*(hn_g[:2] - dn_g[:2]))),
        'height_pipeline_m': h_pipe, 'height_corrected_m': h_corr,
        'drone_tilt_deg': tilt,
        'pred_pipeline_px': px_pipe.tolist(), 'pred_corrected_px': px_corr.tolist(),
        'detected_px': None if det is None else det.tolist(),
        'detection': info,
        'in_frame_pipeline': bool(0 <= px_pipe[0] < intr['width'] and 0 <= px_pipe[1] < intr['height']),
        'in_frame_corrected': bool(0 <= px_corr[0] < intr['width'] and 0 <= px_corr[1] < intr['height']),
    }
    if det is not None:
        rec['err_pipeline_px'] = float(np.linalg.norm(det - px_pipe))
        rec['err_corrected_px'] = float(np.linalg.norm(det - px_corr))
        rec['err_pipeline_m'] = rec['err_pipeline_px'] * mpp_pipe
        rec['err_corrected_m'] = rec['err_corrected_px'] * mpp_corr

    out_dir.mkdir(parents=True, exist_ok=True)
    Image.fromarray(rgb).save(out_dir / f'frame_{tag}.png')
    annotate(rgb, [(px_pipe, [255, 0, 0]), (px_corr, [0, 128, 255]),
                   (det, [0, 255, 0])], out_dir / f'annotated_{tag}.png')
    return rec


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--out', default='results/20260921_homography_alignment_check')
    ap.add_argument('--tag', default='current')
    ap.add_argument('--once', action='store_true',
                    help='single read-only measurement at the current geometry')
    ap.add_argument('--goto-lead', type=float, default=None,
                    help='move the drone to this lead ahead of the Husky (global '
                         'frame) before measuring; COMMANDS THE DRONE')
    ap.add_argument('--agl', type=float, default=10.0,
                    help='height above the Husky ground plane for --goto-lead')
    add_overwrite_argument(ap)
    args = ap.parse_args()
    guard_outputs([REPO / args.out / name for name in (f'frame_{args.tag}.png', f'annotated_{args.tag}.png', f'measurement_{args.tag}.json')], overwrite=args.overwrite)

    intr = load_nadir_camera_intrinsics(PILOT_CFG, 'Drone1', '3')
    offs = spawn_offsets()
    car = airsim.CarClient(port=41452); car.confirmConnection()
    drone = airsim.MultirotorClient(port=41451); drone.confirmConnection()

    out_dir = REPO / args.out
    moved = None
    if args.goto_lead is not None:
        moved = goto_lead(car, drone, offs, args.goto_lead, args.agl)
        print(f"stationed: target={['%.2f' % v for v in moved['target_local']]} "
              f"reached={['%.2f' % v for v in moved['reached_local']]} "
              f"err={moved['position_error_m']:.3f} m")
    rec = measure(car, drone, intr, offs, out_dir, args.tag)
    if moved:
        rec['station'] = moved
        rec['commanded_lead_m'] = args.goto_lead
        rec['commanded_agl_m'] = args.agl

    print(f"\nspawn offsets (NED m): Husky1={offs['Husky1']}  Drone1={offs['Drone1']}")
    print(f"fx={intr['fx']:.2f} px   mm/px @ pipeline height = "
          f"{1000 * rec['height_pipeline_m'] / intr['fx']:.3f}")
    print(f"drone tilt = {rec['drone_tilt_deg']:.2f} deg\n")
    print(f"{'convention':<12}{'height(m)':>11}{'lead(m)':>9}{'pred px':>18}{'in frame':>10}{'err px':>10}{'err m':>9}")
    for k, lbl in (('pipeline', 'pipeline'), ('corrected', 'corrected')):
        p = rec[f'pred_{k}_px']
        ep = rec.get(f'err_{k}_px'); em = rec.get(f'err_{k}_m')
        print(f'{lbl:<12}{rec[f"height_{k}_m"]:>11.3f}{rec[f"lead_{k}_m"]:>9.2f}'
              f'{f"({p[0]:.0f}, {p[1]:.0f})":>18}{str(rec[f"in_frame_{k}"]):>10}'
              f'{"-" if ep is None else f"{ep:.1f}":>10}{"-" if em is None else f"{em:.3f}":>9}')
    d = rec['detection']
    print(f"\nfiducial: {'DETECTED at (%.0f, %.0f)' % tuple(rec['detected_px']) if rec['detected_px'] else 'NOT DETECTED'}"
          f"   peak/median energy margin = {d['margin']:.0f}x   blob = {d.get('extent_px')}")

    (out_dir / f'measurement_{args.tag}.json').write_text(json.dumps(rec, indent=2))
    print(f"\nwrote {out_dir}/measurement_{args.tag}.json and annotated_{args.tag}.png")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

#!/usr/bin/env python3
"""SIMULATION ONLY: probes for the test-track workstream (positive control, 2026-09-26).

Sub-commands
------------
lift   --agl A                 get the drone airborne above the Husky with the method that works on
                               Rural Australia (docs/knowledge_base/simulator.md, 2026-09-26):
                               enableApiControl + arm, teleport to altitude, hoverAsync, then
                               moveToPositionAsync(..., YawMode(False, 0)).join()
photo  --n N --e E --agl A --out F.png [--yaw 0]
                               north-up (yaw 0) nadir photo from camera "3" with the drone A m above
                               the Husky's ground height (or above the ground measured by depth when
                               --agl-from-depth); writes F.png and F.json (drone pose, depth at the
                               centre, metres per pixel)
drive  --heading H --distance D --speed S --out DIR [--tag T]
                               drive the Husky straight on heading H for D metres at S m/s and log
                               IMU + pose from the SAME process at the RPC rate (for drive-over
                               feasibility tests, not for datasets); DIR/imu.txt (t ax ay az gx gy gz),
                               DIR/pose.txt (t x y z qw qx qy qz roll pitch), DIR/meta.json
place  --n N --e E --heading H teleport the Husky to (N, E) with heading H via
                               run_route_session.Rig.place (depth-measured ground, drop from 1 m under
                               slomo 0.05, check that it rests)

Frames: AirSim NED of the current session, metres; Husky frame (drone frame = Husky frame - DRONE_OFF).
Never talks to a physical robot.
"""

if __package__:
    from .field.output_safety import guard_outputs, add_overwrite_argument
else:
    try:
        from field.output_safety import guard_outputs, add_overwrite_argument
    except ModuleNotFoundError:  # file-based test imports from the repository root
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument
import argparse
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
import run_route_session as rrs  # noqa: E402  (DRONE_OFF, yaw_of; imports hercules_cosysairsim)

airsim = rrs.airsim
OFF = rrs.DRONE_OFF
HFOV_DEG = 60.0


def clients():
    car = airsim.CarClient(port=41452, timeout_value=15); car.confirmConnection()
    dr = airsim.MultirotorClient(port=41451, timeout_value=20); dr.confirmConnection()
    return car, dr


def drone_state(dr):
    k = dr.getMultirotorState("Drone1").kinematics_estimated
    o, v = k.orientation, k.linear_velocity
    tilt = math.degrees(math.acos(max(-1, min(1, 1 - 2 * (o.x_val ** 2 + o.y_val ** 2)))))
    return k.position, tilt, math.sqrt(v.x_val ** 2 + v.y_val ** 2 + v.z_val ** 2), rrs.yaw_of(o)


def claim(dr):
    """2026-09-26: enableApiControl(True) on a drone that is ALREADY under API control and
    flying resets SimpleFlight and the drone free-falls (-18 m -> ground in 2 s). Claim control
    and arm only when needed."""
    if not dr.isApiControlEnabled("Drone1"):
        dr.enableApiControl(True, "Drone1")
    if dr.getMultirotorState("Drone1").landed_state == airsim.LandedState.Landed:
        dr.armDisarm(True, "Drone1")


def move_drone(dr, n, e, z_ned_husky_frame, yaw_deg=0.0, speed=4.0, settle_s=45.0):
    """Move the drone (target given in the HUSKY frame) and wait until still. Moves shorter than
    ~1 m are ignored by moveToPositionAsync here (lookahead), which is harmless for probes."""
    claim(dr)
    dr.moveToPositionAsync(n - OFF[0], e - OFF[1], z_ned_husky_frame - OFF[2], speed,
                           drivetrain=airsim.DrivetrainType.MaxDegreeOfFreedom,
                           yaw_mode=airsim.YawMode(False, yaw_deg), vehicle_name="Drone1").join()
    dr.hoverAsync(vehicle_name="Drone1")
    t0, calm = time.time(), 0
    while time.time() - t0 < settle_s:
        _, tilt, spd, _ = drone_state(dr)
        calm = calm + 1 if (tilt < 0.5 and spd < 0.08) else 0
        if calm >= 4:
            return True
        time.sleep(0.5)
    return False


def lift(car, dr, agl):
    h = car.simGetVehiclePose("Husky1").position
    d = dr.simGetVehiclePose("Drone1").position
    cur = h.z_val - (d.z_val + OFF[2])
    print(f"drone {cur:.2f} m above the Husky", flush=True)
    claim(dr)
    tz = h.z_val - agl - OFF[2]
    if cur < agl - 2.0:
        # 2026-09-26: teleporting a LANDED drone and then hovering lets it free-fall back
        # (motors idle). Command the climb first, then teleport, then hover at once.
        dr.moveToZAsync(tz, 3.0, vehicle_name="Drone1"); time.sleep(0.3)
        dr.simSetVehiclePose(airsim.Pose(airsim.Vector3r(d.x_val, d.y_val, tz),
                                         airsim.Quaternionr(0, 0, 0, 1)), True, vehicle_name="Drone1")
        dr.hoverAsync(vehicle_name="Drone1"); time.sleep(3.0)
    ok = move_drone(dr, h.x_val + 4.0, h.y_val, h.z_val - agl, 0.0, 3.0)
    d = dr.simGetVehiclePose("Drone1").position
    now = h.z_val - (d.z_val + OFF[2])
    print(f"drone now {now:.2f} m above the Husky ({'settled' if ok else 'NOT settled'})", flush=True)
    return abs(now - agl) < 2.0


def depth_centre(dr):
    r = dr.simGetImages([airsim.ImageRequest("3", airsim.ImageType.DepthPlanar, True, False)],
                        vehicle_name="Drone1")[0]
    dep = np.asarray(r.image_data_float, dtype=np.float32).reshape(r.height, r.width)
    c = dep[r.height // 2 - 6: r.height // 2 + 6, r.width // 2 - 6: r.width // 2 + 6]
    c = c[np.isfinite(c) & (c < 1000)]
    return (float(np.median(c)) if c.size else None), dep


def photo(car, dr, n, e, agl, out, yaw=0.0, agl_from_depth=False):
    h = car.simGetVehiclePose("Husky1").position
    ok = move_drone(dr, n, e, h.z_val - agl, yaw, 5.0)
    if agl_from_depth:
        g, _ = depth_centre(dr)
        if g is not None:
            p = dr.simGetVehiclePose("Drone1").position
            ok = move_drone(dr, n, e, p.z_val + OFF[2] + g - 0.1 - agl, yaw, 2.0)
    pos, tilt, spd, dyaw = drone_state(dr)
    rs = dr.simGetImages([airsim.ImageRequest("3", airsim.ImageType.Scene, False, True)],
                         vehicle_name="Drone1")
    g, dep = depth_centre(dr)
    out = Path(out); out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(rs[0].image_data_uint8)
    np.save(out.with_suffix(".depth.npy"), dep)
    width = rs[0].width
    mpp = (2 * g * math.tan(math.radians(HFOV_DEG / 2)) / width) if g else None
    meta = {"drone_husky_frame_ned": [pos.x_val + OFF[0], pos.y_val + OFF[1], pos.z_val + OFF[2]],
            "husky_ned": [h.x_val, h.y_val, h.z_val], "yaw_deg": math.degrees(dyaw),
            "tilt_deg": tilt, "speed_m_s": spd, "settled": ok,
            "centre_depth_m": g, "m_per_px": mpp, "px": [rs[0].width, rs[0].height],
            "fov_deg": HFOV_DEG, "image_up": "north when yaw_deg ~ 0; image right = east"}
    out.with_suffix(".json").write_text(json.dumps(meta, indent=1))
    print(f"photo {out}: drone ({meta['drone_husky_frame_ned'][0]:.1f},{meta['drone_husky_frame_ned'][1]:.1f}) "
          f"depth {g if g is None else round(g, 2)} m, {mpp if mpp is None else round(mpp * 1000, 1)} mm/px, "
          f"yaw {meta['yaw_deg']:.1f}, tilt {tilt:.2f}, {'settled' if ok else 'NOT settled'}", flush=True)
    return meta


def rpy(q):
    w, x, y, z = q.w_val, q.x_val, q.y_val, q.z_val
    roll = math.atan2(2 * (w * x + y * z), 1 - 2 * (x * x + y * y))
    pitch = math.asin(max(-1.0, min(1.0, 2 * (w * y - z * x))))
    return roll, pitch


def drive(car, dr, heading_deg, distance, speed, out, glide_agl=None, timeout=None):
    """Straight drive with closed-loop speed (same gains as drive_straight_capture.py with
    --throttle-ki 0.3). Logs every IMU/pose read; duplicates are kept (filter offline)."""
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    hold = math.radians(heading_deg)
    hp0 = car.simGetVehiclePose("Husky1"); p0 = hp0.position
    car.enableApiControl(True, "Husky1")
    ctl = airsim.CarControls()
    fi = open(out / "imu.txt", "w"); fp = open(out / "pose.txt", "w")
    t0_ns = None; speed_int = 0.0; dt_ctl = 0.05; last_ctl = 0.0; last_glide = 0.0
    stuck_ref = [time.time(), p0.x_val, p0.y_val]; stuck = None
    tmax = timeout or (distance / speed + 25.0)
    ts = time.time()
    try:
        while time.time() - ts < tmax:
            imu = car.getImuData("imu", "Husky1")
            if t0_ns is None:
                t0_ns = imu.time_stamp
            a, g = imu.linear_acceleration, imu.angular_velocity
            fi.write(f"{(imu.time_stamp - t0_ns) * 1e-9:.6f} {a.x_val:.6f} {a.y_val:.6f} {a.z_val:.6f} "
                     f"{g.x_val:.6f} {g.y_val:.6f} {g.z_val:.6f}\n")
            now = time.time()
            if now - last_ctl >= dt_ctl:
                last_ctl = now
                cs = car.getCarState("Husky1")
                k = cs.kinematics_estimated; pos, q = k.position, k.orientation
                r, pt = rpy(q)
                fp.write(f"{(cs.timestamp - t0_ns) * 1e-9:.6f} {pos.x_val:.6f} {pos.y_val:.6f} {pos.z_val:.6f} "
                         f"{q.w_val:.6f} {q.x_val:.6f} {q.y_val:.6f} {q.z_val:.6f} {r:.6f} {pt:.6f} {cs.speed:.4f}\n")
                yaw = rrs.yaw_of(q)
                err = math.atan2(math.sin(hold - yaw), math.cos(hold - yaw))
                ctl.steering = max(-1.0, min(1.0, 0.9 * err))
                e_v = speed - cs.speed
                speed_int = max(-0.5 / 0.3, min(0.5 / 0.3, speed_int + e_v * dt_ctl))
                ctl.throttle = max(0.0, min(0.85, 0.55 * e_v + 0.3 * speed_int + 0.35))
                ctl.brake = 0.0
                car.setCarControls(ctl, "Husky1")
                if math.hypot(pos.x_val - p0.x_val, pos.y_val - p0.y_val) >= distance:
                    break
                if now - stuck_ref[0] >= 3.0:
                    moved = math.hypot(pos.x_val - stuck_ref[1], pos.y_val - stuck_ref[2])
                    if now - ts > 5.0 and moved < 0.15:
                        stuck = f"no progress: {moved:.2f} m in 3 s at ({pos.x_val:.2f},{pos.y_val:.2f})"
                        print("STUCK", stuck, flush=True)
                        break
                    stuck_ref[:] = [now, pos.x_val, pos.y_val]
                if glide_agl is not None and now - last_glide > 2.0:
                    last_glide = now
                    v = k.linear_velocity
                    dr.moveToPositionAsync(pos.x_val + 4 * math.cos(yaw) + 2 * v.x_val - OFF[0],
                                           pos.y_val + 4 * math.sin(yaw) + 2 * v.y_val - OFF[1],
                                           p0.z_val - glide_agl - OFF[2], 2.0,
                                           drivetrain=airsim.DrivetrainType.MaxDegreeOfFreedom,
                                           yaw_mode=airsim.YawMode(False, 0.0), vehicle_name="Drone1")
    finally:
        ctl.throttle, ctl.brake = 0.0, 1.0
        car.setCarControls(ctl, "Husky1"); time.sleep(1.0)
        ctl.brake = 0.0; car.setCarControls(ctl, "Husky1")
        car.enableApiControl(False, "Husky1")
        fi.close(); fp.close()
    p1 = car.simGetVehiclePose("Husky1").position
    meta = {"heading_deg": heading_deg, "distance_m": distance, "speed_m_s": speed,
            "start": [p0.x_val, p0.y_val, p0.z_val], "end": [p1.x_val, p1.y_val, p1.z_val],
            "stuck": stuck, "t0_ns": t0_ns, "duration_s": time.time() - ts,
            "imu_cols": "t ax ay az gx gy gz (every RPC read; duplicates kept)",
            "pose_cols": "t x y z qw qx qy qz roll pitch speed"}
    (out / "meta.json").write_text(json.dumps(meta, indent=1))
    print(f"drive done: ({p0.x_val:.2f},{p0.y_val:.2f}) -> ({p1.x_val:.2f},{p1.y_val:.2f}), "
          f"stuck={stuck}", flush=True)
    return meta


def place(n, e, heading_deg, agl=20.0):
    """Reuse the proven run_route_session.Rig.place (drone over the destination, depth-measured
    ground, drop from 1 m under slomo 0.05, verify resting)."""
    rig = rrs.Rig(agl, 4.0)
    claim(rig.drone)
    err = rig.place(n, e, math.radians(heading_deg), lambda m: print(m, flush=True))
    print("place:", "OK" if err is None else f"FAILED: {err}", flush=True)
    return err is None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("lift"); s.add_argument("--agl", type=float, default=20.0)
    s = sub.add_parser("photo")
    s.add_argument("--n", type=float, required=True); s.add_argument("--e", type=float, required=True)
    s.add_argument("--agl", type=float, default=20.0); s.add_argument("--out", required=True)
    s.add_argument("--yaw", type=float, default=0.0); s.add_argument("--agl-from-depth", action="store_true")
    s = sub.add_parser("drive")
    s.add_argument("--heading", type=float, required=True); s.add_argument("--distance", type=float, required=True)
    s.add_argument("--speed", type=float, default=0.9); s.add_argument("--out", required=True)
    s.add_argument("--glide-agl", type=float, default=None)
    s = sub.add_parser("place")
    s.add_argument("--n", type=float, required=True); s.add_argument("--e", type=float, required=True)
    s.add_argument("--heading", type=float, required=True); s.add_argument("--agl", type=float, default=20.0)
    add_overwrite_argument(ap)
    a = ap.parse_args()
    guard_outputs(([Path(a.out).with_suffix(s) for s in ('.png','.depth.npy','.json')] if a.cmd == 'photo' else [a.out] if a.cmd == 'drive' else []), overwrite=a.overwrite)
    car, dr = clients()
    if a.cmd == "lift":
        return 0 if lift(car, dr, a.agl) else 2
    if a.cmd == "photo":
        photo(car, dr, a.n, a.e, a.agl, a.out, a.yaw, a.agl_from_depth); return 0
    if a.cmd == "drive":
        m = drive(car, dr, a.heading, a.distance, a.speed, a.out, a.glide_agl)
        return 0 if not m["stuck"] else 2
    if a.cmd == "place":
        return 0 if place(a.n, a.e, a.heading, a.agl) else 2


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Autonomous straight-line capture that never touches the LiDAR.

WHY NOT autonomous_avoid_capture.py
-----------------------------------
That driver steers by LiDAR obstacle avoidance, and UnrealLidarSensor::shootLaser
segfaults on foliage-dense scenes (SIGSEGV at UnrealLidarSensor.cpp:309, a null
dereference inside the parallel ray loop). It killed a forest session on
2026-09-22. Fixing it means a plugin rebuild, and a rebuild is exactly what can
silently delete the GFrameCounter kinematics guard -- after which captures look
healthy and are worthless.

On a track you laid out yourself there is nothing to avoid. What is needed is a
repeatable traverse, not obstacle avoidance. So this drives a straight heading
with a proportional steering correction and no LiDAR call anywhere, which lets
30-50 runs be collected unattended without touching C++.

SPEED CONTROL
-------------
Samples require 0.3-1.5 m/s sustained, and yield collapses outside it: one
instant outside the band discards the whole ~2.3 s window. Throttle is closed
on measured speed rather than set open-loop, because terrain roughness changes
the speed a given throttle produces -- which is the entire point of the track.

Every stream is stamped with the simulator clock and rebased by one origin,
matching scripts/record_manual_drive_capture.py.
"""
import argparse
import json
import math
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.append("/home/holetown/hercules_ws/HERCULES/PythonClient")
import hercules_cosysairsim as airsim

DRONE_KP, DRONE_VMAX, DRONE_DEADBAND, DRONE_SMOOTH = 0.8, 5.0, 0.35, 0.30


def yaw_of(q):
    return math.atan2(2 * (q.w_val * q.z_val + q.x_val * q.y_val),
                      1 - 2 * (q.y_val ** 2 + q.z_val ** 2))


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--duration", type=float, default=180.0)
    ap.add_argument("--target-speed", type=float, default=0.9,
                    help="inside the accepted 0.3-1.5 band; 0.85-1.0 is what "
                         "historically yielded samples")
    ap.add_argument("--heading-deg", type=float, default=None,
                    help="heading to hold; default is the Husky's heading at start")
    ap.add_argument("--steer-kp", type=float, default=0.9)
    ap.add_argument("--throttle-kp", type=float, default=0.55)
    ap.add_argument("--max-throttle", type=float, default=0.85)
    ap.add_argument("--reverse-at-m", type=float, default=0.0,
                    help="drive out this far then turn around and repeat; 0 = "
                         "straight only. Turns are outside the label window, so "
                         "the turn itself yields nothing and that is expected.")
    ap.add_argument("--image-hz", type=float, default=1.0)
    ap.add_argument("--pose-hz", type=float, default=5.0)
    ap.add_argument("--control-hz", type=float, default=20.0)
    ap.add_argument("--hover-agl", type=float, default=10.0)
    ap.add_argument("--lead", type=float, default=4.0)
    ap.add_argument("--car-port", type=int, default=41452)
    ap.add_argument("--tag", default="straight")
    a = ap.parse_args()

    car = airsim.CarClient(port=a.car_port); car.confirmConnection()
    drone = airsim.MultirotorClient(port=41451); drone.confirmConnection()

    spawn = {"Husky1": [0.0, 0.0, 0.0], "Drone1": [0.0, 0.0, 0.0]}
    try:
        veh = json.loads((Path.home() / "Documents" / "AirSim" / "settings.json")
                         .read_text()).get("Vehicles", {})
        for n in spawn:
            v = veh.get(n, {})
            spawn[n] = [float(v.get(ax, 0.0)) for ax in ("X", "Y", "Z")]
    except Exception as exc:
        print(f"WARNING: spawn offsets unreadable ({exc}); assuming 0")
    off = [spawn["Husky1"][i] - spawn["Drone1"][i] for i in range(3)]
    print(f"spawn offsets: {spawn} -> station shift {off}")

    st0 = car.getCarState("Husky1")
    hp0 = car.simGetVehiclePose("Husky1")
    ground = hp0.position.z_val
    target_z = ground + off[2] - a.hover_agl
    half_fov = a.hover_agl * math.tan(math.radians(30.0))
    hold = math.radians(a.heading_deg) if a.heading_deg is not None else yaw_of(hp0.orientation)
    start_xy = (hp0.position.x_val, hp0.position.y_val)
    print(f"ground={ground:.3f}  drone target z={target_z:.3f}  "
          f"holding heading {math.degrees(hold):.1f} deg  footprint +/-{half_fov:.2f} m")

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out = Path("/home/holetown/resource_aware_exploration/experiments") / \
        f"{stamp}_{a.tag}_capture"
    (out / "Drone1" / "rgb").mkdir(parents=True, exist_ok=True)
    (out / "Husky1").mkdir(parents=True, exist_ok=True)

    drone.enableApiControl(True, "Drone1")
    drone.armDisarm(True, "Drone1")
    if drone.simGetVehiclePose("Drone1").position.z_val > target_z + 3.0:
        p = drone.simGetVehiclePose("Drone1"); p.position.z_val = target_z
        drone.simSetVehiclePose(p, True, vehicle_name="Drone1"); time.sleep(2.0)
    try:
        drone.takeoffAsync(vehicle_name="Drone1"); time.sleep(3.0)
        drone.moveToZAsync(target_z, 3.0, vehicle_name="Drone1")
        for _ in range(20):
            if abs(drone.simGetVehiclePose("Drone1").position.z_val - target_z) < 1.5:
                break
            time.sleep(0.5)
    except Exception as exc:
        print(f"takeoff/moveToZ: {exc}")

    t0_ns = int(st0.timestamp)
    print(f"simulator-clock origin t0_ns={t0_ns}")
    imu_proc = subprocess.Popen(
        [sys.executable, str(Path(__file__).with_name("imu_logger.py")),
         str(out / "Husky1" / "imu.txt"), "--duration", str(a.duration + 4.0),
         "--port", str(a.car_port),
         "--pose-out", str(out / "Husky1" / "pose_world_frame.txt"),
         "--pose-hz", str(a.pose_hz), "--t0-ns", str(t0_ns)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    car.enableApiControl(True, "Husky1")
    ctl = airsim.CarControls()
    f_dp = open(out / "Drone1" / "pose_world_frame.txt", "w")
    dt = 1.0 / a.control_hz
    img_every = max(1, int(round(a.control_hz / a.image_hz)))
    dvx = dvy = 0.0
    nimg = seen = 0
    direction = 1.0
    valid_s = 0.0
    t_start = time.time()
    print(f"\n*** DRIVING {a.duration:.0f}s at {a.target_speed:.2f} m/s -- no LiDAR ***\n")
    try:
        i = 0
        while (time.time() - t_start) < a.duration:
            tick = time.time()
            hp = car.simGetVehiclePose("Husky1")
            cs = car.getCarState("Husky1")
            spd = float(cs.speed)
            hyaw = yaw_of(hp.orientation)

            want = hold if direction > 0 else hold + math.pi
            err = math.atan2(math.sin(want - hyaw), math.cos(want - hyaw))
            ctl.steering = max(-1.0, min(1.0, a.steer_kp * err))
            ctl.throttle = max(0.0, min(a.max_throttle,
                                        a.throttle_kp * (a.target_speed - spd) + 0.35))
            ctl.brake = 0.0
            ctl.handbrake = False
            car.setCarControls(ctl, "Husky1")

            if 0.3 <= spd <= 1.5 and abs(err) < 0.2:
                valid_s += dt

            if a.reverse_at_m > 0:
                travelled = math.hypot(hp.position.x_val - start_xy[0],
                                       hp.position.y_val - start_xy[1])
                if travelled > a.reverse_at_m:
                    direction *= -1.0
                    start_xy = (hp.position.x_val, hp.position.y_val)

            dp = drone.simGetVehiclePose("Drone1")
            sx = hp.position.x_val + off[0] + a.lead * math.cos(hyaw)
            sy = hp.position.y_val + off[1] + a.lead * math.sin(hyaw)
            ex, ey = sx - dp.position.x_val, sy - dp.position.y_val
            e = math.hypot(ex, ey)
            if e < DRONE_DEADBAND:
                tx = ty = 0.0
            else:
                g = min(DRONE_KP * e, DRONE_VMAX) / e
                tx, ty = ex * g, ey * g
            dvx += DRONE_SMOOTH * (tx - dvx); dvy += DRONE_SMOOTH * (ty - dvy)
            drone.moveByVelocityZAsync(
                dvx, dvy, target_z, dt * 2.0,
                drivetrain=airsim.DrivetrainType.MaxDegreeOfFreedom,
                yaw_mode=airsim.YawMode(False, math.degrees(hyaw)),
                vehicle_name="Drone1")

            if i % img_every == 0:
                r = drone.simGetImages(
                    [airsim.ImageRequest("3", airsim.ImageType.Scene, False, True)],
                    vehicle_name="Drone1")
                if r and r[0].width > 0:
                    t_img = (int(r[0].time_stamp) - t0_ns) * 1e-9
                    (out / "Drone1" / "rgb" / f"{t_img:.6f}.png").write_bytes(
                        bytes(r[0].image_data_uint8))
                    nimg += 1
                ms = drone.getMultirotorState("Drone1")
                kp = ms.kinematics_estimated; dq = kp.orientation
                t_dp = (int(ms.timestamp) - t0_ns) * 1e-9
                f_dp.write(f"{t_dp:.6f} {kp.position.x_val:.6f} {kp.position.y_val:.6f} "
                           f"{kp.position.z_val:.6f} {dq.w_val:.6f} {dq.x_val:.6f} "
                           f"{dq.y_val:.6f} {dq.z_val:.6f}\n")
                f_dp.flush()
                gap = math.hypot(hp.position.x_val + off[0] - dp.position.x_val,
                                 hp.position.y_val + off[1] - dp.position.y_val)
                if gap < half_fov:
                    seen += 1
                el = time.time() - t_start
                print(f"t={el:6.1f}s spd={spd:5.2f} hdg_err={math.degrees(err):+6.1f}deg "
                      f"usable={valid_s:6.1f}s husky={gap:5.2f}/{half_fov:4.1f}m "
                      f"{'SEEN' if gap < half_fov else 'OUT '} frames={nimg}", flush=True)
            i += 1
            rest = dt - (time.time() - tick)
            if rest > 0:
                time.sleep(rest)
    except KeyboardInterrupt:
        print("\nstopped by operator")
    finally:
        ctl.throttle = 0.0; ctl.brake = 1.0
        try:
            car.setCarControls(ctl, "Husky1")
            time.sleep(1.0)
            ctl.brake = 0.0; car.setCarControls(ctl, "Husky1")
            car.enableApiControl(False, "Husky1")   # hand the vehicle back
        except Exception:
            pass
        f_dp.close()
        drone.moveByVelocityZAsync(0, 0, target_z, 1.0,
                                   yaw_mode=airsim.YawMode(False, 0.0),
                                   vehicle_name="Drone1")
        # Write provenance BEFORE waiting on the subprocess: a hang here must not
        # cost the run its metadata, which is what happened on 2026-09-21.
        (out / "clock_reference.txt").write_text(
            "Shared simulator-clock origin for every stream in this capture.\n\n"
            f"t0_ns = {t0_ns}  (simulator nanoseconds)\n\n"
            "  imagery       ImageResponse.time_stamp\n"
            "  drone pose    getMultirotorState().timestamp, pose from the\n"
            "                kinematics_estimated of the SAME response\n"
            "  vehicle pose  getCarState().timestamp, pose from the\n"
            "                kinematics_estimated of the SAME response\n"
            "  vehicle IMU   getImuData().time_stamp\n\n"
            "No wall clocks; no stream rebased to its own first sample.\n")
        elapsed = time.time() - t_start
        imu_path = out / "Husky1" / "imu.txt"
        try:
            imu_proc.wait(timeout=max(10.0, a.duration + 10.0))
        except Exception as exc:
            print(f"imu_logger wait: {exc}")
        n_imu = sum(1 for _ in imu_path.open()) if imu_path.exists() else 0
        (out / "metadata.json").write_text(json.dumps({
            "created": stamp, "drive_mode": "autonomous_straight_no_lidar",
            "human_teleop": False,
            "note": "Heading-hold driving with closed-loop speed. No LiDAR call is "
                    "made anywhere, avoiding the UnrealLidarSensor segfault.",
            "ground_ned_z": ground, "clock": "simulator", "t0_ns": t0_ns,
            "clock_reference": "clock_reference.txt",
            "hover_agl_m": a.hover_agl, "lead_m": a.lead,
            "target_speed_m_s": a.target_speed,
            "heading_hold_deg": math.degrees(hold),
            "spawn_offsets_ned": spawn, "duration_s": elapsed,
            "frames": nimg, "frames_with_husky_in_footprint": seen,
            "imu_rows": n_imu, "usable_motion_s": round(valid_s, 2),
        }, indent=2) + "\n")
        print(f"\nDONE frames={nimg} ({seen} with the Husky in frame) "
              f"imu_rows={n_imu} usable={valid_s:.1f}s -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

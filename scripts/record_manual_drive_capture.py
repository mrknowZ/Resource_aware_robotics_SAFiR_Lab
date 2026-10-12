#!/usr/bin/env python3
"""Passive capture while a HUMAN drives the Husky. Never touches the car.

Why this exists rather than scripts/record_human_drive.py: that script polls the
IMU from a THREAD inside the same process that deserialises nadir PNGs. The GIL
then starves the poller -- measured at 1469-3705 lost ticks, against 0-5 when the
poller is a separate PROCESS. A capture whose IMU is irregular is rejected
outright by ml.aerial_features (window_labels performs no resampling), so the
drive is wasted. Here scripts/imu_logger.py runs as a subprocess, exactly as
scripts/autonomous_avoid_capture.py does -- the configuration that produced
333.3 Hz with 3 missed ticks and zero pose gaps on 2026-09-21.

This process only:
  * holds the UAV on station ahead of the Husky and logs its pose,
  * grabs nadir frames,
  * records metadata (including ground_ned_z, which the importer requires).

It issues no car command of any kind: no setCarControls, no reset, no
simSetVehiclePose on Husky1. The human drives.

Per-vehicle origins: simGetVehiclePose is measured from each vehicle's OWN spawn
(PawnSimApi::getPose -> toLocalNed), so the station point and hover height both
carry the spawn offset from settings.json. Omitting the X offset is what put
every patch of the 2026-09-20 dataset 3 m from its label.
"""

if __package__:
    from .field.output_safety import guard_outputs
else:
    try:
        from field.output_safety import guard_outputs
    except ModuleNotFoundError:  # file-based test imports from the repository root
        from scripts.field.output_safety import guard_outputs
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
    ap.add_argument("--duration", type=float, default=180.0,
                    help="hard stop. With --valid-seconds the run may end sooner")
    ap.add_argument("--valid-seconds", type=float, default=0.0,
                    help="stop once this many seconds of USABLE motion have been "
                         "banked (speed in band, yaw rate in band, no pose gap). "
                         "0 disables. Driving too fast then costs time, not data: "
                         "the run simply continues until the quota is met.")
    ap.add_argument("--speed-hi", type=float, default=1.5,
                    help="upper speed bound the label window accepts")
    ap.add_argument("--speed-lo", type=float, default=0.3)
    ap.add_argument("--yaw-rate-max", type=float, default=0.2)
    ap.add_argument("--image-hz", type=float, default=1.0,
                    help="nadir frame rate; 1.0 matches the captures that yielded")
    ap.add_argument("--pose-hz", type=float, default=5.0,
                    help="Husky pose rate; 5 Hz is the rate that gave zero gaps")
    ap.add_argument("--control-hz", type=float, default=10.0)
    ap.add_argument("--hover-agl", type=float, default=10.0)
    ap.add_argument("--lead", type=float, default=4.0,
                    help="metres ahead of the Husky to hold station, TRUE ground "
                         "distance (the spawn offset is applied below)")
    ap.add_argument("--car-port", type=int, default=41452)
    ap.add_argument("--tag", default="manual_drive")
    args = ap.parse_args()

    car = airsim.CarClient(port=args.car_port); car.confirmConnection()
    drone = airsim.MultirotorClient(port=41451); drone.confirmConnection()

    spawn = {"Husky1": [0.0, 0.0, 0.0], "Drone1": [0.0, 0.0, 0.0]}
    try:
        veh = json.loads((Path.home() / "Documents" / "AirSim" / "settings.json")
                         .read_text()).get("Vehicles", {})
        for name in spawn:
            v = veh.get(name, {})
            spawn[name] = [float(v.get(ax, 0.0)) for ax in ("X", "Y", "Z")]
    except Exception as exc:
        print(f"WARNING: spawn offsets unreadable ({exc}); assuming 0")
    off = [spawn["Husky1"][i] - spawn["Drone1"][i] for i in range(3)]
    print(f"spawn offsets: Husky1={spawn['Husky1']} Drone1={spawn['Drone1']} "
          f"-> station shift (x,y,z)={off}")

    ground = car.simGetVehiclePose("Husky1").position.z_val
    target_z = ground + off[2] - args.hover_agl
    half_fov_m = args.hover_agl * math.tan(math.radians(30.0))
    print(f"husky ground(NED)={ground:.3f}  drone target z={target_z:.3f}  "
          f"({args.hover_agl:.0f} m AGL, footprint half-width {half_fov_m:.2f} m)")

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out = Path("/home/holetown/resource_aware_exploration/experiments") / \
        f"{stamp}_{args.tag}_capture"
    guard_outputs([out])
    (out / "Drone1" / "rgb").mkdir(parents=True, exist_ok=True)
    (out / "Husky1").mkdir(parents=True, exist_ok=True)

    drone.enableApiControl(True, "Drone1")
    drone.armDisarm(True, "Drone1")
    if drone.simGetVehiclePose("Drone1").position.z_val > target_z + 3.0:
        p = drone.simGetVehiclePose("Drone1")
        p.position.z_val = target_z
        drone.simSetVehiclePose(p, True, vehicle_name="Drone1")
        time.sleep(2.0)
    # Never .join() these: a ground-locked drone never arrives and join blocks
    # forever. Fire and poll.
    try:
        drone.takeoffAsync(vehicle_name="Drone1")
        time.sleep(3.0)
        drone.moveToZAsync(target_z, 3.0, vehicle_name="Drone1")
        for _ in range(20):
            if abs(drone.simGetVehiclePose("Drone1").position.z_val - target_z) < 1.5:
                break
            time.sleep(0.5)
    except Exception as exc:
        print(f"takeoff/moveToZ: {exc}")

    # ONE CLOCK. Every stream -- imagery, drone pose, vehicle pose, IMU -- is
    # stamped with the SIMULATOR clock and rebased by this single origin. The
    # previous design gave each stream its own zero (parent wall clock,
    # subprocess wall clock, first IMU sample), and the subprocess starts 1-2 s
    # after its parent, so the timelines were offset by an unmeasured amount --
    # up to 1.7 m of position error at 0.87 m/s.
    t0_ns = int(car.getCarState("Husky1").timestamp)
    print(f"simulator-clock origin t0_ns={t0_ns}")

    # IMU + Husky pose in a SEPARATE PROCESS -- see module docstring.
    imu_proc = subprocess.Popen(
        [sys.executable, str(Path(__file__).with_name("imu_logger.py")),
         str(out / "Husky1" / "imu.txt"),
         "--duration", str(args.duration + 4.0),
         "--port", str(args.car_port),
         "--pose-out", str(out / "Husky1" / "pose_world_frame.txt"),
         "--pose-hz", str(args.pose_hz),
         "--t0-ns", str(t0_ns)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    f_dp = open(out / "Drone1" / "pose_world_frame.txt", "w")
    dt = 1.0 / args.control_hz
    img_every = max(1, int(round(args.control_hz / args.image_hz)))
    dvx = dvy = 0.0
    nimg = 0
    seen = 0
    t0 = time.time()
    quota = args.valid_seconds
    print(f"\n*** RECORDING -- DRIVE NOW ***")
    if quota > 0:
        print(f"    target: {quota:.0f}s of USABLE motion (hard stop at {args.duration:.0f}s)")
    else:
        print(f"    fixed {args.duration:.0f}s")
    print(f"    keep speed between {args.speed_lo:.1f} and {args.speed_hi:.1f} m/s, turns gentle.")
    print("    Over-speed is not recorded as usable -- the run just runs longer.\n")
    valid_s = 0.0
    prev_t = None
    prev_yaw = None
    over = 0
    total_ticks = 0
    try:
        i = 0
        while (time.time() - t0) < args.duration:
            tick = time.time()
            el = tick - t0
            hp = car.simGetVehiclePose("Husky1")
            dp = drone.simGetVehiclePose("Drone1")
            hyaw = yaw_of(hp.orientation)
            # Live validity accounting, mirroring the label window's criteria so
            # the operator sees the same verdict the pipeline will reach. This is
            # feedback only -- it issues no car command.
            spd_now = car.getCarState("Husky1").speed
            total_ticks += 1
            if prev_t is not None:
                gap = tick - prev_t
                yr = abs(math.atan2(math.sin(hyaw - prev_yaw),
                                    math.cos(hyaw - prev_yaw)) / max(gap, 1e-6))
                good = (args.speed_lo <= spd_now <= args.speed_hi
                        and yr <= args.yaw_rate_max and gap <= 0.3)
                if good:
                    valid_s += gap
                elif spd_now > args.speed_hi:
                    over += 1
            prev_t, prev_yaw = tick, hyaw
            if quota > 0 and valid_s >= quota:
                print(f"\nquota met: {valid_s:.1f}s of usable motion banked")
                break
            # Station point in the DRONE's own frame (hence off[0]/off[1]).
            sx = hp.position.x_val + off[0] + args.lead * math.cos(hyaw)
            sy = hp.position.y_val + off[1] + args.lead * math.sin(hyaw)
            ex, ey = sx - dp.position.x_val, sy - dp.position.y_val
            err = math.hypot(ex, ey)
            if err < DRONE_DEADBAND:
                tx = ty = 0.0
            else:
                g = min(DRONE_KP * err, DRONE_VMAX) / err
                tx, ty = ex * g, ey * g
            dvx += DRONE_SMOOTH * (tx - dvx)
            dvy += DRONE_SMOOTH * (ty - dvy)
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
                    # Name the frame by the SIMULATOR time it was captured, from
                    # the response itself -- not by elapsed wall time.
                    t_img = (int(r[0].time_stamp) - t0_ns) * 1e-9
                    (out / "Drone1" / "rgb" / f"{t_img:.6f}.png").write_bytes(
                        bytes(r[0].image_data_uint8))
                    nimg += 1
                # Drone pose and its simulator timestamp from one response, so
                # the pose and the time it carries cannot drift apart.
                ms = drone.getMultirotorState("Drone1")
                kp = ms.kinematics_estimated
                dq = kp.orientation
                t_dp = (int(ms.timestamp) - t0_ns) * 1e-9
                f_dp.write(f"{t_dp:.6f} {kp.position.x_val:.6f} {kp.position.y_val:.6f} "
                           f"{kp.position.z_val:.6f} {dq.w_val:.6f} {dq.x_val:.6f} "
                           f"{dq.y_val:.6f} {dq.z_val:.6f}\n")
                f_dp.flush()
                # TRUE ground distance nadir->Husky, both vehicles in one frame.
                gap = math.hypot(hp.position.x_val + off[0] - dp.position.x_val,
                                 hp.position.y_val + off[1] - dp.position.y_val)
                if gap < half_fov_m:
                    seen += 1
                off_nadir = math.hypot(hp.position.x_val + off[0] - dp.position.x_val,
                                       hp.position.y_val + off[1] - dp.position.y_val)
                verdict = ('TOO FAST' if spd_now > args.speed_hi else
                           'too slow' if spd_now < args.speed_lo else 'ok      ')
                bar = f'{valid_s:5.1f}s usable' + (f'/{quota:.0f}' if quota > 0 else '')
                print(f"t={el:6.1f}s  speed={spd_now:5.2f} {verdict}  {bar}  "
                      f"husky {off_nadir:5.2f}/{half_fov_m:4.1f}m "
                      f"{'SEEN' if off_nadir < half_fov_m else 'OUT '}  frames={nimg}",
                      flush=True)
            i += 1
            rest = dt - (time.time() - tick)
            if rest > 0:
                time.sleep(rest)
    except KeyboardInterrupt:
        print("\nstopped early by operator")
    finally:
        f_dp.close()
        drone.moveByVelocityZAsync(0, 0, target_z, 1.0,
                                   yaw_mode=airsim.YawMode(False, 0.0),
                                   vehicle_name="Drone1")
        imu_proc.wait(timeout=30)
        elapsed = time.time() - t0
        imu_path = out / "Husky1" / "imu.txt"
        n_imu = sum(1 for _ in imu_path.open()) if imu_path.exists() else 0
        # Evidence for ml.aerial_features' clock guard. This is not an
        # assertion that the clocks agree -- it records HOW they were made to
        # agree, so the claim can be checked rather than trusted.
        (out / "clock_reference.txt").write_text(
            "Shared simulator-clock origin for every stream in this capture.\n\n"
            f"t0_ns = {t0_ns}  (simulator nanoseconds)\n\n"
            "Each stream is stamped from the simulator clock carried in its own\n"
            "RPC response, then rebased by the single origin above:\n"
            "  imagery          ImageResponse.time_stamp\n"
            "  drone pose       getMultirotorState().timestamp, pose from the\n"
            "                   kinematics_estimated of the SAME response\n"
            "  vehicle pose     getCarState().timestamp, pose from the\n"
            "                   kinematics_estimated of the SAME response\n"
            "  vehicle IMU      getImuData().time_stamp\n\n"
            "No stream uses a wall clock, and no stream is rebased to its own\n"
            "first sample. scripts/imu_logger.py additionally verifies at startup\n"
            "that getCarState().kinematics_estimated matches simGetVehiclePose,\n"
            "and aborts if it does not, so the timestamped pose is the same pose\n"
            "the rest of the pipeline uses.\n\n"
            "Measured on this rig: the three sources agree to 27 ms when sampled\n"
            "together, against the 1-2 s offset of the previous multi-origin\n"
            "design.\n")
        (out / "metadata.json").write_text(json.dumps({
            "created": stamp,
            "map": "/Game/CityMapCalibrated",
            "drive_mode": "human_teleop",
            "human_teleop": True,
            "note": "Husky1 driven by a human operator. This process issued no "
                    "car command of any kind.",
            "ground_ned_z": ground,
            "clock": "simulator", "t0_ns": t0_ns,
            "clock_reference": "clock_reference.txt",
            "hover_agl_m": args.hover_agl,
            "lead_m": args.lead,
            "spawn_offsets_ned": spawn,
            "duration_s": elapsed,
            "image_hz_requested": args.image_hz,
            "pose_hz_requested": args.pose_hz,
            "frames": nimg,
            "frames_with_husky_in_footprint": seen,
            "imu_rows": n_imu,
            "usable_motion_s": round(valid_s, 2),
            "valid_seconds_target": quota,
            "over_speed_ticks": over,
            "control_ticks": total_ticks,
            "speed_bounds_m_s": [args.speed_lo, args.speed_hi],
        }, indent=2) + "\n")
        pct = 100.0 * over / max(total_ticks, 1)
        print(f"\nDONE  frames={nimg} ({seen} with the Husky in frame)  "
              f"imu_rows={n_imu}")
        print(f"      usable motion banked: {valid_s:.1f}s   over-speed ticks: "
              f"{over}/{total_ticks} ({pct:.0f}%)")
        print(f"      -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

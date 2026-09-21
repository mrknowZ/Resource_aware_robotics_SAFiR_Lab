#!/usr/bin/env python3
"""Passive recorder for a HUMAN-DRIVEN Husky1 run, with Drone1 nadir overhead.

Deliberately NEVER calls enableApiControl/setCarControls on Husky1 -- doing so
would steal the vehicle from the operator's keyboard mid-drive. The Husky is
read only. Drone1 IS commanded, purely to hold station overhead for the aerial
imagery.

This is the capture the project's protocol actually asks for: Fortin et al.
derive traversability labels from a human driving the UGV, and this repo's
rules require a human at the keyboard. Every prior capture in this session was
autonomous and labelled as such; this one records human_teleop=true.

Sampling notes carried over from the autonomous recorder:
  * IMU runs in its OWN thread on its OWN RPC connection. Sharing one loop with
    pose/image calls capped the rate near 17 Hz; Mz needs a 1-30 Hz band, so
    >60 Hz is wanted and the ACHIEVED unique rate is recorded, never assumed.
  * Drone altitude is measured from the ground, not assumed to be z=0, and is
    corrected for AirSim's per-vehicle pose origin (NedTransform.cpp:15-19).
"""
import argparse
import json
import math
import sys
import threading
import time
from pathlib import Path

sys.path.append("/home/holetown/hercules_ws/HERCULES/PythonClient")
import hercules_cosysairsim as airsim

# Drone station-keeping gains. VMAX must exceed the Husky's driving speed or
# the drone can never close a gap once it falls behind.
DRONE_KP = 0.55
DRONE_VMAX = 2.5
DRONE_DEADBAND = 0.35
DRONE_SMOOTH = 0.30


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--duration", type=float, default=100.0)
    ap.add_argument("--image-hz", type=float, default=3.0)
    ap.add_argument("--pose-hz", type=float, default=20.0)
    ap.add_argument("--hover-agl", type=float, default=10.0)   # paper uses ~10 m
    ap.add_argument("--site-id", default="citymap_human_01")
    ap.add_argument("--no-drone", action="store_true",
                    help="record ground data only; do not fly Drone1")
    args = ap.parse_args()

    stamp = time.strftime("%Y%m%d_%H%M%S")
    out = Path("/home/holetown/resource_aware_exploration/experiments") / \
        f"{stamp}_human_teleop_capture"
    (out / "Drone1" / "rgb").mkdir(parents=True, exist_ok=True)
    (out / "Husky1").mkdir(parents=True, exist_ok=True)

    car = airsim.CarClient(port=41452); car.confirmConnection()
    drone = airsim.MultirotorClient(port=41451); drone.confirmConnection()

    ground = car.simGetVehiclePose("Husky1").position.z_val
    spawn_h = spawn_d = 0.0
    off_x = off_y = 0.0
    try:
        with open(Path.home() / "Documents" / "AirSim" / "settings.json") as fh:
            veh = json.load(fh).get("Vehicles", {})
        spawn_h = float(veh.get("Husky1", {}).get("Z", 0.0))
        spawn_d = float(veh.get("Drone1", {}).get("Z", 0.0))
        # X/Y need the same per-vehicle-origin correction as Z: the station
        # error below subtracts the drone's LOCAL x/y from the Husky's LOCAL
        # x/y, so the 3 m spawn X offset parked the drone 3 m north of the
        # Husky instead of overhead. See
        # results/20260921_homography_alignment_check.
        off_x = (float(veh.get("Husky1", {}).get("X", 0.0))
                 - float(veh.get("Drone1", {}).get("X", 0.0)))
        off_y = (float(veh.get("Husky1", {}).get("Y", 0.0))
                 - float(veh.get("Drone1", {}).get("Y", 0.0)))
    except Exception as exc:
        print(f"WARNING: spawn offsets unreadable ({exc})")
    target = ground + (spawn_h - spawn_d) - args.hover_agl
    print(f"station XY offset (Husky-local -> Drone-local): "
          f"({off_x:+.2f}, {off_y:+.2f}) m")
    print(f"husky ground={ground:.2f}  drone hover target={target:.2f}")

    if not args.no_drone:
        drone.enableApiControl(True, "Drone1")
        drone.armDisarm(True, "Drone1")
        if drone.simGetVehiclePose("Drone1").position.z_val > target + 3.0:
            p = drone.simGetVehiclePose("Drone1")
            p.position.z_val = target
            drone.simSetVehiclePose(p, True, vehicle_name="Drone1")
            time.sleep(2.0)
        try:
            drone.takeoffAsync(vehicle_name="Drone1")
            time.sleep(3.0)
            drone.moveToZAsync(target, 3.0, vehicle_name="Drone1")
        except Exception as exc:
            print(f"drone takeoff: {exc}")
        for _ in range(8):
            time.sleep(1.0)
            if abs(drone.simGetVehiclePose("Drone1").position.z_val - target) < 2.0:
                break
        print(f"drone z={drone.simGetVehiclePose('Drone1').position.z_val:.2f}")

    f_imu = open(out / "Husky1" / "imu.txt", "w")
    f_hp = open(out / "Husky1" / "pose_world_frame.txt", "w")
    f_dp = open(out / "Drone1" / "pose_world_frame.txt", "w")

    dvx = dvy = 0.0
    t0 = time.time()
    imu_rows = []
    stop = threading.Event()

    def imu_worker():
        # Timestamp from the SENSOR, not the wall clock. The simulated IMU ticks
        # at 333.3 Hz with dt = 3.000 ms and jitter measured at exactly 0.000,
        # but wall-clock observation time is dominated by RPC scheduling, which
        # produced max|dt/median-1| = 487 and got the data rejected outright
        # (window_labels does no resampling and refuses irregular sampling).
        # Only append when the sensor timestamp advances, so repeated polls of
        # the same sample are never written.
        c2 = airsim.CarClient(port=41452)
        c2.confirmConnection()
        last_ts = None
        while not stop.is_set():
            try:
                s = c2.getImuData(imu_name="imu", vehicle_name="Husky1")
            except Exception:
                continue
            ts = int(s.time_stamp)
            if ts == last_ts:
                continue
            last_ts = ts
            la, av = s.linear_acceleration, s.angular_velocity
            imu_rows.append((ts, la.x_val, la.y_val, la.z_val,
                             av.x_val, av.y_val, av.z_val))

    th = threading.Thread(target=imu_worker, daemon=True)
    th.start()

    print(f"\n*** RECORDING {args.duration:.0f}s -- DRIVE NOW ***\n")
    dt = 1.0 / args.pose_hz
    img_every = max(1, int(round(args.pose_hz / args.image_hz)))
    i = nimg = 0
    try:
        while (time.time() - t0) < args.duration:
            tick = time.time()
            el = tick - t0

            hp = car.simGetVehiclePose("Husky1")
            q = hp.orientation
            f_hp.write(f"{el:.6f} {hp.position.x_val:.6f} {hp.position.y_val:.6f} "
                       f"{hp.position.z_val:.6f} {q.w_val:.6f} {q.x_val:.6f} "
                       f"{q.y_val:.6f} {q.z_val:.6f}\n")

            if i % img_every == 0 and not args.no_drone:
                r = drone.simGetImages(
                    [airsim.ImageRequest("3", airsim.ImageType.Scene, False, True)],
                    vehicle_name="Drone1")
                if r and r[0].width > 0:
                    (out / "Drone1" / "rgb" / f"{el:.6f}.png").write_bytes(
                        bytes(r[0].image_data_uint8))
                    nimg += 1
                dp = drone.simGetVehiclePose("Drone1")
                dq = dp.orientation
                f_dp.write(f"{el:.6f} {dp.position.x_val:.6f} {dp.position.y_val:.6f} "
                           f"{dp.position.z_val:.6f} {dq.w_val:.6f} {dq.x_val:.6f} "
                           f"{dq.y_val:.6f} {dq.z_val:.6f}\n")
                # Smooth proportional velocity tracking with a low-pass
                # filter. moveToPositionAsync restarts an accel/decel profile on
                # every call, which made the drone surge and brake and smeared
                # the nadir frame. Explicit YawMode(False, 0.0) is mandatory:
                # without it the drone inherited a saturated yaw-rate command
                # and span at -4.0 rad/s, rotating every aerial frame.
                ex = hp.position.x_val + off_x - dp.position.x_val
                ey = hp.position.y_val + off_y - dp.position.y_val
                derr = math.hypot(ex, ey)
                if derr < DRONE_DEADBAND:
                    tx = ty = 0.0
                else:
                    g = min(DRONE_KP * derr, DRONE_VMAX) / derr
                    tx, ty = ex * g, ey * g
                dvx += DRONE_SMOOTH * (tx - dvx)
                dvy += DRONE_SMOOTH * (ty - dvy)
                drone.moveByVelocityZAsync(
                    dvx, dvy, target, 0.8,
                    drivetrain=airsim.DrivetrainType.MaxDegreeOfFreedom,
                    yaw_mode=airsim.YawMode(False, 0.0), vehicle_name="Drone1")
                st = car.getCarState("Husky1")
                print(f"  t={el:5.1f}s  speed={st.speed:5.2f} m/s  "
                      f"pos=({hp.position.x_val:7.2f},{hp.position.y_val:7.2f}) frames={nimg}")

            i += 1
            rest = dt - (time.time() - tick)
            if rest > 0:
                time.sleep(rest)
    finally:
        stop.set()
        th.join(timeout=3.0)
        # Rebase sensor nanoseconds to seconds from the first sample so the
        # column matches the pose file's convention. Spacing is preserved
        # exactly; nothing is interpolated.
        if imu_rows:
            ts0 = imu_rows[0][0]
            for row in imu_rows:
                t_rel = (row[0] - ts0) / 1e9
                f_imu.write(" ".join(f"{v:.6f}" for v in (t_rel,) + row[1:]) + "\n")
        for f in (f_imu, f_hp, f_dp):
            f.close()

    elapsed = time.time() - t0
    uniq = len({r[0] for r in imu_rows})
    pose = [(r[1], r[2]) for r in []]
    (out / "metadata.json").write_text(json.dumps({
        "created": stamp,
        "map": "/Game/CityMapCalibrated",
        "site_id": args.site_id,
        "drive_mode": "human_teleop",
        "human_teleop": True,
        "note": "Husky1 driven by a human operator at the keyboard. Drone1 was "
                "commanded only to hold station overhead for nadir imagery.",
        "ground_ned_z": ground,
        "hover_agl_m": args.hover_agl,
        "duration_s": elapsed,
        "imu_samples": len(imu_rows),
        "imu_unique_samples": uniq,
        "imu_unique_hz": uniq / elapsed if elapsed else 0.0,
        "frames": nimg,
    }, indent=2))
    print(f"\nDONE  imu_unique_hz={uniq/elapsed if elapsed else 0:.1f}  "
          f"frames={nimg}  -> {out}")


if __name__ == "__main__":
    main()

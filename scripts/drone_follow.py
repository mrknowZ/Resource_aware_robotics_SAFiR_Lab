#!/usr/bin/env python3
"""Keep Drone1 centred over Husky1 at a fixed height, nadir camera pointing down.

Run this while driving: the UAV tracks the UGV so the Husky stays inside the
nadir footprint. At 12 m altitude with a 60 deg FOV the ground footprint is
only about 14 m across, so an offset of ~7 m already puts the Husky at the edge
of frame and the patch under it is lost.

Design notes, all from measurements on this rig:
  * Proportional VELOCITY control, not repeated moveToPositionAsync. Re-issuing
    position goals every tick restarts an accel/decel profile each time, so the
    drone surged and braked and the nadir view swung.
  * Explicit YawMode(False, 0.0). Without it the drone inherited a saturated
    yaw-rate command and span at -4.0 rad/s -- a full turn every ~1.6 s. It
    still flew level so telemetry looked fine, but every frame was rotated.
  * Altitude is derived from the Husky's own resting height and the per-vehicle
    spawn offset (simGetVehiclePose is per-vehicle-origin, NedTransform.cpp:15).
  * Deadband stops the drone hunting when it is already overhead.

Read-only with respect to Husky1: never touches the car's controls.
"""
import argparse
import json
import math
import sys
import time
from pathlib import Path

sys.path.append("/home/holetown/hercules_ws/HERCULES54/PythonClient")
import hercules_cosysairsim as airsim

# Drone1 nadir camera "3" in settings.json: square sensor, 60 deg FOV.
CAM_FOV_DEG = 60.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--agl", type=float, default=8.0, help="height above ground (m)")
    ap.add_argument("--kp", type=float, default=0.8)
    ap.add_argument("--vmax", type=float, default=5.0,
                    help="speed cap. With a forward lead the station point swings "
                         "faster than the Husky during turns, so a 2.0 cap let the "
                         "drone fall 41 m behind its target. Needs real headroom.")
    ap.add_argument("--deadband", type=float, default=0.35)
    ap.add_argument("--hz", type=float, default=8.0)
    ap.add_argument("--smooth", type=float, default=0.30,
                    help="velocity low-pass factor (0-1). Lower = smoother. "
                         "Raw proportional output steps abruptly when the error "
                         "changes, which jolts the airframe and smears the nadir "
                         "frame; filtering the command removes that.")
    ap.add_argument("--lead", type=float, default=4.0,
                    help="metres AHEAD of the Husky, along its heading, to hold "
                         "station. The method images terrain the UGV is about to "
                         "cross, so the UAV leads rather than sitting on top. "
                         "Keep below ~half the footprint (11.5 m at 10 m AGL) or "
                         "the Husky leaves frame.")
    ap.add_argument("--align-yaw", action="store_true", default=True,
                    help="rotate the UAV so its nose matches the Husky's heading, "
                         "so the nadir frame is aligned with the direction of "
                         "travel. Note the frame then rotates as the UGV turns; "
                         "the importer accounts for drone yaw when projecting "
                         "patches, so this is consistent, not a problem.")
    ap.add_argument("--no-align-yaw", dest="align_yaw", action="store_false")
    ap.add_argument("--duration", type=float, default=0.0, help="0 = run until stopped")
    args = ap.parse_args()

    car = airsim.CarClient(port=41452); car.confirmConnection()
    drone = airsim.MultirotorClient(port=41451); drone.confirmConnection()

    # simGetVehiclePose is PER-VEHICLE-ORIGIN (PawnSimApi::getPose -> toLocalNed,
    # NedTransform.cpp:15-19): each vehicle's pose is measured from its OWN spawn
    # point. Correcting only Z -- as this script did until 2026-09-21 -- left the
    # 3 m spawn X offset in the station-keeping error, so a commanded 4 m lead
    # flew the drone 7 m ahead in truth and pushed the Husky out of the nadir
    # footprint. Measured in results/20260921_homography_alignment_check.
    spawn = {"Husky1": [0.0, 0.0, 0.0], "Drone1": [0.0, 0.0, 0.0]}
    try:
        veh = json.loads((Path.home() / "Documents" / "AirSim" / "settings.json")
                         .read_text()).get("Vehicles", {})
        for name in spawn:
            v = veh.get(name, {})
            spawn[name] = [float(v.get(ax, 0.0)) for ax in ("X", "Y", "Z")]
    except Exception as exc:
        print(f"WARNING: could not read spawn offsets ({exc}); assuming 0")
    # Husky-local -> Drone-local translation, applied to the station point.
    off = [spawn["Husky1"][i] - spawn["Drone1"][i] for i in range(3)]
    spawn_h, spawn_d = spawn["Husky1"][2], spawn["Drone1"][2]
    offset = off[2]
    print(f"spawn offsets: Husky1={spawn['Husky1']} Drone1={spawn['Drone1']} "
          f"-> station shift (x,y,z)={off}")

    ground = car.simGetVehiclePose("Husky1").position.z_val
    target_z = ground + offset - args.agl
    print(f"husky ground={ground:.2f} offset={offset:+.2f} -> drone target z={target_z:.2f} "
          f"({args.agl:.0f} m AGL)")

    drone.enableApiControl(True, "Drone1")
    drone.armDisarm(True, "Drone1")
    dz = drone.simGetVehiclePose("Drone1").position.z_val
    if dz > target_z + 3.0:
        p = drone.simGetVehiclePose("Drone1")
        p.position.z_val = target_z
        drone.simSetVehiclePose(p, True, vehicle_name="Drone1")
        time.sleep(2.0)
        drone.takeoffAsync(vehicle_name="Drone1")
        time.sleep(3.0)

    def husky_yaw_deg():
        q = car.simGetVehiclePose("Husky1").orientation
        return math.degrees(math.atan2(2 * (q.w_val * q.z_val + q.x_val * q.y_val),
                                       1 - 2 * (q.y_val ** 2 + q.z_val ** 2)))

    yaw_hold = airsim.YawMode(False, 0.0)
    dt = 1.0 / args.hz
    vx = vy = 0.0
    t0 = time.time()
    print("following -- Ctrl-C to stop\n")
    try:
        while args.duration <= 0 or (time.time() - t0) < args.duration:
            hp_full = car.simGetVehiclePose("Husky1")
            h = hp_full.position
            d = drone.simGetVehiclePose("Drone1").position
            hy = math.radians(husky_yaw_deg())
            # Station point sits args.lead metres ahead along the Husky heading,
            # expressed in the DRONE's local frame so it is directly comparable
            # with d.x_val/d.y_val -- hence the off[0]/off[1] spawn correction.
            tx_pos = h.x_val + off[0] + args.lead * math.cos(hy)
            ty_pos = h.y_val + off[1] + args.lead * math.sin(hy)
            ex, ey = tx_pos - d.x_val, ty_pos - d.y_val
            err = math.hypot(ex, ey)
            if err < args.deadband:
                tx = ty = 0.0
            else:
                g = min(args.kp * err, args.vmax) / err
                tx, ty = ex * g, ey * g
            # Low-pass the command so the drone eases in and out of motion.
            # Stepping straight to the proportional target jolts the airframe,
            # and at 8 m the footprint is only ~9 m across so any jolt visibly
            # smears the frame.
            vx += args.smooth * (tx - vx)
            vy += args.smooth * (ty - vy)
            ymode = (airsim.YawMode(False, husky_yaw_deg())
                     if args.align_yaw else yaw_hold)
            drone.moveByVelocityZAsync(
                vx, vy, target_z, dt * 2.0,
                drivetrain=airsim.DrivetrainType.MaxDegreeOfFreedom,
                yaw_mode=ymode, vehicle_name="Drone1")
            agl = h.z_val + offset - d.z_val
            # TRUE ground distance from nadir to the Husky: both vehicles put in
            # one frame by shifting the Husky into the drone's.
            husky_in_frame = math.hypot(h.x_val + off[0] - d.x_val,
                                        h.y_val + off[1] - d.y_val)
            # Half-width of the nadir footprint at this height from the real
            # camera FOV, so "is the Husky visible" is measured, not assumed.
            half_fov_m = agl * math.tan(math.radians(CAM_FOV_DEG / 2.0))
            seen = "SEEN" if husky_in_frame < half_fov_m else "OUT OF FRAME"
            flag = "OK " if err < 2.0 else "catching up"
            dq = drone.simGetVehiclePose("Drone1").orientation
            dyaw = math.degrees(math.atan2(2 * (dq.w_val * dq.z_val + dq.x_val * dq.y_val),
                                           1 - 2 * (dq.y_val ** 2 + dq.z_val ** 2)))
            hy = husky_yaw_deg()
            derr = ((dyaw - hy + 180) % 360) - 180
            print(f"\rstation_err={err:5.2f} m  lead={args.lead:.1f}m  husky_offset="
                  f"{husky_in_frame:5.2f}m/{half_fov_m:4.1f}m  agl={agl:5.1f}m  "
                  f"yaw_err={derr:+5.1f}deg  {seen:12s} {flag:11s}",
                  end="", flush=True)
            time.sleep(dt)
    except KeyboardInterrupt:
        print("\nstopped")
    finally:
        drone.moveByVelocityZAsync(0, 0, target_z, 1.0, yaw_mode=yaw_hold,
                                   vehicle_name="Drone1")


if __name__ == "__main__":
    main()

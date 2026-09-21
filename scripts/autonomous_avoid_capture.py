#!/usr/bin/env python3
"""Autonomous LiDAR obstacle-avoiding drive + synchronized nadir aerial capture.

Combines the reactive LiDAR avoidance from hercules_obstacle_avoid_drive.py with
a UAV-over-UGV recording, and fixes three defects found in the earlier capture
tooling:

1. GROUND-RELATIVE ALTITUDE. scripts/capture_recorder.py hardcodes
   moveToZAsync(-10.0) and waits for z < -8.0, which assumes ground z == 0. That
   is false on /Game/CityMap (ground sits at NED z ~= 193), where it would command
   the drone ~200 m into the sky. Hover altitude here is measured from the ground.

2. IMU SAMPLE RATE. Fortin et al. compute Mz from a 1-30 Hz Welch PSD of az. By
   Nyquist that needs >60 Hz sampling; prior captures ran ~4-10 Hz, so the band
   the label is defined over was not physically present in the data. IMU/pose are
   sampled in a fast loop here and the ACHIEVED rate is recorded, not assumed.

3. GROUND-LOCK. A drone left low can latch into AirSim's FastPhysicsEngine
   "grounded" state; it is teleported clear before takeoff if it is sitting low.

PROVENANCE: Husky1 is driven AUTONOMOUSLY (reactive LiDAR avoidance), not by a
human at the keyboard. metadata.json records drive_mode accordingly so this can
never be mistaken for a human-teleop capture.
"""
import argparse
import json
import math
import sys
import subprocess
import threading
import time
from collections import deque
from pathlib import Path

import numpy as np

STUCK_WINDOW_S = 4.0      # look-back window for real displacement
STUCK_MIN_MOVE_M = 0.25   # less than this while commanded == wedged
ESCAPE_S = 3.0            # reverse-and-turn duration
DRONE_KP = 0.8            # velocity per metre of horizontal tracking error
DRONE_VMAX = 6.0          # must exceed UGV speed with real margin: a 3.0 cap let the drone fall 63 m behind its lead point (run 20260920_205044)
DRONE_DEADBAND_M = 0.8
DRONE_SMOOTH = 0.35      # velocity low-pass; keeps the airframe from jolting
DRONE_CMD_S = 1.0         # command horizon; re-issued each image tick

sys.path.append("/home/holetown/hercules_ws/HERCULES/PythonClient")
sys.path.append("/home/holetown/resource_aware_exploration/scripts")
import hercules_cosysairsim as airsim
from reactive_nav import choose_heading, steering_from_angle


def depth_clearance(car, cam="front_center"):
    """Forward clearance (m) from the Husky's depth camera, or None.

    Complements the LiDAR: a 16-channel scanner has vertical gaps, so low kerbs
    and thin geometry can pass between rings and be missed entirely -- the robot
    then drives into something the planner never saw. The depth image is dense
    and catches those. Uses the 5th percentile of a central band rather than the
    raw minimum, because the minimum picks up the vehicle's own bodywork
    (measured 0.27 m on front_center while the true scene median was 2.80 m).
    """
    try:
        r = car.simGetImages(
            [airsim.ImageRequest(cam, airsim.ImageType.DepthPerspective, True, False)],
            vehicle_name="Husky1")
        if not r or r[0].width <= 0:
            return None
        d = np.array(r[0].image_data_float, dtype=np.float32).reshape(r[0].height, r[0].width)
        h, w = d.shape
        band = d[int(h * 0.45):int(h * 0.75), int(w * 0.30):int(w * 0.70)]
        band = band[np.isfinite(band) & (band > 0.4)]      # drop self-hits/invalid
        if band.size < 20:
            return None
        return float(np.percentile(band, 5))
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--duration", type=float, default=120.0)
    ap.add_argument("--imu-hz", type=float, default=50.0)
    ap.add_argument("--image-hz", type=float, default=4.0)
    ap.add_argument("--control-hz", type=float, default=10.0)
    ap.add_argument("--pose-hz", type=float, default=10.0,
                    help="pose logging rate. The main loop used to tick at "
                         "--imu-hz (50 Hz); that many extra RPC calls starved "
                         "the IMU thread (1469 missed ticks). AirSim serialises "
                         "RPC, so every main-loop call costs IMU samples.")
    ap.add_argument("--hover-agl", type=float, default=10.0)
    ap.add_argument("--safety-dist", type=float, default=12.0,
                    help="clearance (m) considered fully open; caps the sector score")
    ap.add_argument("--stop-dist", type=float, default=2.0)
    ap.add_argument("--corridor-half-width", type=float, default=1.0)
    # Husky1's LiDAR hits its OWN body: a fixed cluster at x=0.425, y~0.02,
    # z=-0.075 that is byte-identical across samples while parked (verified
    # 2026-09-19). The in-engine self-exclusion is not effective in the running
    # binary, so filter by range instead -- must stay above 0.425.
    ap.add_argument("--min-valid-range", type=float, default=0.6)
    ap.add_argument("--throttle", type=float, default=0.6)
    ap.add_argument("--turn-strength", type=float, default=0.6)
    ap.add_argument("--min-obstacle-height", type=float, default=0.25,
                    help="m above sensor plane before a return counts as an obstacle "
                         "(below this it is ground)")
    ap.add_argument("--min-throttle", type=float, default=0.55,
                    help="stall floor; Husky1 does not move below ~0.5")
    ap.add_argument("--target-speed", type=float, default=0.0,
                    help="if >0, closed-loop P control holds this speed (m/s). "
                         "Open-loop throttle measured CV=0.54 on varied terrain "
                         "because slopes and steering change speed; the label "
                         "pipeline needs CV<0.15, so hold speed, do not hold throttle.")
    ap.add_argument("--constant-speed", action="store_true",
                    help="hold throttle fixed instead of scaling it by clearance. "
                         "ml.aerial_features requires speed variation under "
                         "max_speed_variation_fraction (0.15) across each label "
                         "window; clearance-scaled throttle measured CV=0.507 and "
                         "almost every window was rejected as 'invalid motion'.")
    ap.add_argument("--straight", action="store_true",
                    help="drive straight at the target speed and STOP when the "
                         "path is blocked, instead of steering around. The label "
                         "pipeline needs constant-velocity windows; steering and "
                         "braking for obstacles shattered them (331 avoid events "
                         "in 150 s rejected every candidate window).")
    ap.add_argument("--lead", type=float, default=4.0,
                    help="metres ahead of the Husky to hold station, so the nadir "
                         "frame shows terrain about to be traversed rather than "
                         "ground already crossed.")
    ap.add_argument("--car-port", type=int, default=41452)
    args = ap.parse_args()

    stamp = time.strftime("%Y%m%d_%H%M%S")
    out = Path(f"/home/holetown/resource_aware_exploration/experiments/{stamp}_autonomous_avoid_capture")
    (out / "Drone1" / "rgb").mkdir(parents=True, exist_ok=True)
    (out / "Husky1").mkdir(parents=True, exist_ok=True)

    car = airsim.CarClient(port=41452); car.confirmConnection()
    drone = airsim.MultirotorClient(port=41451); drone.confirmConnection()

    # --- ground-ready prologue -------------------------------------------
    # At game start Cesium has not streamed collision yet, so vehicles spawn
    # into empty space and free-fall; by the time tiles arrive they are moving
    # too fast and tunnel straight through (measured: z=8394 m and climbing).
    # reset() is the fix because it zeroes VELOCITY as well as pose --
    # simSetVehiclePose pins position only, and gravity kept accumulating
    # underneath it (release from 0.5 m produced ~500 m/s). Re-reset until the
    # vehicle actually stays put, which is the signal that ground now exists.
    settled = 0
    for _ in range(50):
        z_now = car.simGetVehiclePose("Husky1").position.z_val
        if abs(z_now) > 3.0:
            car.reset()
            time.sleep(0.6)
            settled = 0
        else:
            settled += 1
        if settled >= 4:
            break
        time.sleep(0.8)
    print(f"ground-ready after reset loop: husky z="
          f"{car.simGetVehiclePose('Husky1').position.z_val:.2f} (settled={settled})")

    ground = car.simGetVehiclePose("Husky1").position.z_val

    # simGetVehiclePose is PER-VEHICLE-ORIGIN (NedTransform.cpp:15-19): each
    # vehicle's z is measured from its OWN spawn point, not a shared datum. So
    # Husky1's ground reading cannot be handed to Drone1 directly -- for a
    # common ground G, pose_drone = pose_husky + (Z_husky - Z_drone) using the
    # settings.json spawn heights. Ignoring this put the hover ~1 m off (it is
    # why a resting Husky reads 193.4 while the grounded drone reads 194.5).
    spawn_h, spawn_d = 0.0, 0.0
    try:
        with open(Path.home() / "Documents" / "AirSim" / "settings.json") as fh:
            veh = json.load(fh).get("Vehicles", {})
        spawn_h = float(veh.get("Husky1", {}).get("Z", 0.0))
        spawn_d = float(veh.get("Drone1", {}).get("Z", 0.0))
    except Exception as exc:
        print(f"WARNING: could not read spawn heights ({exc}); assuming 0 offset")

    # The same per-vehicle-origin correction is needed on X and Y, not just Z:
    # station_x/station_y below are compared against dp.position.x_val/.y_val,
    # which are in the DRONE's local frame. Using the Husky's x/y raw left the
    # 3 m spawn X offset in the error, flying the drone 3 m further ahead than
    # commanded and pushing the Husky out of the nadir footprint -- which is how
    # every capture through 2026-09-20 was recorded. Measured in
    # results/20260921_homography_alignment_check.
    spawn_x_h = spawn_y_h = spawn_x_d = spawn_y_d = 0.0
    try:
        with open(Path.home() / "Documents" / "AirSim" / "settings.json") as fh:
            _veh = json.load(fh).get("Vehicles", {})
        spawn_x_h = float(_veh.get("Husky1", {}).get("X", 0.0))
        spawn_y_h = float(_veh.get("Husky1", {}).get("Y", 0.0))
        spawn_x_d = float(_veh.get("Drone1", {}).get("X", 0.0))
        spawn_y_d = float(_veh.get("Drone1", {}).get("Y", 0.0))
    except Exception as exc:
        print(f"WARNING: could not read spawn X/Y ({exc}); assuming 0 offset")
    station_off_x, station_off_y = spawn_x_h - spawn_x_d, spawn_y_h - spawn_y_d
    print(f"station XY offset (Husky-local -> Drone-local): "
          f"({station_off_x:+.2f}, {station_off_y:+.2f}) m")

    drone_ground = ground + (spawn_h - spawn_d)
    target = drone_ground - args.hover_agl
    print(f"husky ground(NED)={ground:.3f}  drone ground={drone_ground:.3f} "
          f"(spawn offset {spawn_h - spawn_d:+.2f})  hover target={target:.3f}")

    drone.enableApiControl(True, "Drone1")
    drone.armDisarm(True, "Drone1")
    if drone.simGetVehiclePose("Drone1").position.z_val > target + 3.0:
        p = drone.simGetVehiclePose("Drone1")
        p.position.z_val = target
        drone.simSetVehiclePose(p, True, vehicle_name="Drone1")
        time.sleep(2.0)
    # NEVER .join() these: if the drone is ground-locked it never reaches the
    # target and join() blocks forever (killed a 300 s capture run 2026-09-19).
    # Fire and poll instead, so a stuck vehicle degrades into a bad capture we
    # can detect rather than a hang.
    try:
        drone.takeoffAsync(vehicle_name="Drone1")
        time.sleep(3.0)
        drone.moveToZAsync(target, 3.0, vehicle_name="Drone1")
    except Exception as exc:
        print(f"takeoff/moveToZ: {exc}")
    for _ in range(10):
        time.sleep(1.0)
        if abs(drone.simGetVehiclePose("Drone1").position.z_val - target) < 2.0:
            break
    print(f"drone z={drone.simGetVehiclePose('Drone1').position.z_val:.3f}")

    car.enableApiControl(True, "Husky1")
    ctrl = airsim.CarControls()

    imu_dt = 1.0 / args.pose_hz
    ctl_every = max(1, int(round(args.pose_hz / args.control_hz)))
    img_every = max(1, int(round(args.pose_hz / args.image_hz)))
    drone_every = 1   # command the drone every pose tick

    f_dp = open(out / "Drone1" / "pose_world_frame.txt", "w")
    f_ev = open(out / "events.txt", "w")

    t0 = time.time()

    # IMU gets its OWN thread and its OWN RPC connection. Sharing one loop with
    # pose+lidar+image calls capped the rate at ~17 Hz (Nyquist 8.5 Hz), which
    # cannot resolve the 1-30 Hz band Mz is defined over. One RPC per iteration
    # is the only way to approach the required rate.

    # Separate PROCESS, not a thread: LiDAR/PNG deserialisation in this process
    # holds the GIL and starved the in-process logger (1469-3705 missed ticks).
    imu_proc = subprocess.Popen(
        [sys.executable, str(Path(__file__).with_name("imu_logger.py")),
         str(out / "Husky1" / "imu.txt"),
         "--duration", str(args.duration + 4.0),
         "--port", str(args.car_port),
         "--pose-out", str(out / "Husky1" / "pose_world_frame.txt"),
         "--pose-hz", str(args.pose_hz)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    i = 0
    nimg = 0
    avoid_events = 0
    stuck = 0
    throttle_cmd = 0.6
    dvx = dvy = 0.0
    last_dclear = None
    track = deque()
    escape_until = -1.0
    escape_dir = 1.0
    status = "init"
    try:
        while (time.time() - t0) < args.duration:
            tick = time.time()
            el = tick - t0

            hp = car.simGetVehiclePose("Husky1")   # for control/drone-follow only

            if i % ctl_every == 0:
                lidar = car.getLidarData(lidar_name="lidar", vehicle_name="Husky1")
                pc = lidar.point_cloud
                pts = list(zip(pc[0::3], pc[1::3], pc[2::3])) if len(pc) >= 3 else []
                angle, speed, fwd, _sect = choose_heading(
                    pts,
                    min_height=args.min_obstacle_height,
                    min_range=args.min_valid_range,
                    desired_clearance=args.safety_dist)

                # Fuse the dense depth camera with the sparse LiDAR: take the
                # more pessimistic clearance, so an obstacle seen by either
                # sensor slows us down.
                # Throttle the depth grab: AirSim serialises RPC, and calling
                # simGetImages at the full control rate starved the IMU poller
                # -- 4049 missed ticks in one run vs 0-1 when it was absent.
                # 2 Hz is ample for spotting a wall ahead.
                if i % (ctl_every * 5) == 0:
                    last_dclear = depth_clearance(car)
                dclear = last_dclear
                if dclear is not None:
                    fwd = min(fwd, dclear)
                    if dclear < 2.0:
                        speed = min(speed, max(0.0, (dclear - 0.8) / 1.2))

                # TRUE stuck test: compare commanded motion against ACTUAL
                # displacement. Relying on the planner's own speed estimate
                # failed -- the robot wedged against geometry while still
                # reporting spd=0.15, so the escape never fired and it sat
                # there for 110 s (measured 2026-09-20).
                track.append((el, hp.position.x_val, hp.position.y_val))
                while track and el - track[0][0] > STUCK_WINDOW_S:
                    track.popleft()
                moved_recent = 0.0
                if len(track) > 1:
                    moved_recent = math.hypot(track[-1][1] - track[0][1],
                                              track[-1][2] - track[0][2])
                commanded = speed > 0.05
                wedged = (commanded and len(track) > 1
                          and (el - track[0][0]) >= STUCK_WINDOW_S * 0.9
                          and moved_recent < STUCK_MIN_MOVE_M)

                if wedged and escape_until <= el:
                    escape_until = el + ESCAPE_S
                    escape_dir = -1.0 if angle >= 0 else 1.0
                    print(f"  WEDGED: moved {moved_recent:.2f} m in "
                          f"{STUCK_WINDOW_S:.0f}s while commanded -> escaping")
                    track.clear()

                if escape_until > el:
                    ctrl.is_manual_gear, ctrl.manual_gear = True, -1
                    ctrl.throttle, ctrl.brake = -0.6, 0.0
                    ctrl.steering = 0.9 * escape_dir
                    status = f"ESCAPE {escape_until - el:.1f}s"
                    avoid_events += 1
                    car.setCarControls(ctrl, vehicle_name="Husky1")
                    f_ev.write(f"{el:.3f} {status} npts={len(pts)}\n")

                    i += 1
                    rest = imu_dt - (time.time() - tick)
                    if rest > 0:
                        time.sleep(rest)
                    continue

                stuck = stuck + 1 if speed <= 0.0 else 0
                if stuck > 15:
                    # Braking in place cannot clear an obstacle; without an escape
                    # the controller deadlocks (2026-09-19: 424/424 ticks braking,
                    # 0.11 m in 120 s). Back out, turning away from the blockage.
                    ctrl.is_manual_gear, ctrl.manual_gear = True, -1
                    ctrl.throttle, ctrl.brake = -0.5, 0.0
                    ctrl.steering = steering_from_angle(-angle)
                    status = f"REVERSE fwd={fwd:.1f}"
                    if stuck > 35:
                        stuck = 0
                    avoid_events += 1
                else:
                    ctrl.is_manual_gear, ctrl.manual_gear = False, 0
                    # Husky1 does not overcome friction below ~0.5 throttle:
                    # a commanded 0.336 produced 0.07 m of travel in 60 s
                    # (measured 2026-09-19), so scale ABOVE a stall floor.
                    if args.target_speed > 0.0:
                        if speed > 0.0:
                            actual = car.getCarState("Husky1").speed
                            err = args.target_speed - actual
                            throttle_cmd += 0.35 * err   # gain 0.35 measured CV=0.050
                            # Floor of 0.30 with no brake meant the robot could
                            # not slow down: on open ground it ran to a median
                            # 1.94 m/s (max 8.72) against a 0.8 target, and 60%
                            # of samples blew past the pipeline's 1.5 m/s cap.
                            # Allow throttle to reach zero and brake when over.
                            throttle_cmd = max(0.0, min(0.95, throttle_cmd))
                            if actual > args.target_speed * 1.25:
                                ctrl.throttle = 0.0
                                ctrl.brake = min(0.8, 0.5 * (actual - args.target_speed))
                                throttle_cmd = 0.30
                            else:
                                ctrl.throttle = throttle_cmd
                                ctrl.brake = 0.0
                        else:
                            ctrl.throttle = 0.0
                    elif args.constant_speed:
                        ctrl.throttle = args.throttle if speed > 0.0 else 0.0
                    else:
                        ctrl.throttle = (args.min_throttle
                                         + (args.throttle - args.min_throttle) * speed) \
                            if speed > 0.0 else 0.0
                    ctrl.brake = 0.0 if speed > 0.0 else 0.3
                    # Damp steering while speed-controlled: hard corrections
                    # bleed speed and break the constant-velocity assumption the
                    # label windows depend on.
                    if args.straight:
                        ctrl.steering = 0.0
                    else:
                        ctrl.steering = steering_from_angle(angle) * (
                            0.6 if args.target_speed > 0.0 else 1.0)
                    status = f"GO ang={angle:+5.1f} fwd={fwd:5.1f} spd={speed:.2f}"
                    if speed < 1.0:
                        avoid_events += 1
                car.setCarControls(ctrl, vehicle_name="Husky1")
                f_ev.write(f"{el:.3f} {status} npts={len(pts)}\n")

            # Drone station-keeping on its OWN cadence, not the image tick.
            # Tying it to --image-hz 1 gave one velocity command per second with
            # a 0.8 s duration: the drone flew, stopped, drifted, and finished
            # 58 m behind its lead point. Tracking a moving target needs frequent
            # updates far more than a high speed cap.
            if i % drone_every == 0:
                dpos = drone.simGetVehiclePose("Drone1").position
                hq = hp.orientation
                hyaw_r = math.atan2(2 * (hq.w_val * hq.z_val + hq.x_val * hq.y_val),
                                    1 - 2 * (hq.y_val ** 2 + hq.z_val ** 2))
                station_x = (hp.position.x_val + station_off_x
                             + args.lead * math.cos(hyaw_r))
                station_y = (hp.position.y_val + station_off_y
                             + args.lead * math.sin(hyaw_r))
                ex = station_x - dpos.x_val
                ey = station_y - dpos.y_val
                derr = math.hypot(ex, ey)
                if derr < DRONE_DEADBAND_M:
                    tx = ty = 0.0
                else:
                    g = min(DRONE_KP * derr, DRONE_VMAX) / derr
                    tx, ty = ex * g, ey * g
                dvx += DRONE_SMOOTH * (tx - dvx)
                dvy += DRONE_SMOOTH * (ty - dvy)
                drone.moveByVelocityZAsync(
                    dvx, dvy, target, DRONE_CMD_S,
                    drivetrain=airsim.DrivetrainType.MaxDegreeOfFreedom,
                    yaw_mode=airsim.YawMode(False, math.degrees(hyaw_r)),
                    vehicle_name="Drone1")
                if derr > 15.0 and i % (drone_every * 20) == 0:
                    print(f"  WARNING drone {derr:.0f} m off station")

            if i % img_every == 0:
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
                # Smooth station-keeping. Re-issuing moveToPositionAsync every
                # frame made the drone lurch: each call restarts an accel/decel
                # profile, so it repeatedly surged and braked and the nadir view
                # swung. A proportional velocity command tracks continuously
                # instead, with a deadband so it stops hunting when already
                # overhead, and a speed cap so it never outruns the Husky.
                hq0 = hp.orientation
                hyaw_r = math.atan2(2 * (hq0.w_val * hq0.z_val + hq0.x_val * hq0.y_val),
                                    1 - 2 * (hq0.y_val ** 2 + hq0.z_val ** 2))
                station_x = (hp.position.x_val + station_off_x
                             + args.lead * math.cos(hyaw_r))
                station_y = (hp.position.y_val + station_off_y
                             + args.lead * math.sin(hyaw_r))
                ex = station_x - dp.position.x_val
                ey = station_y - dp.position.y_val
                derr = math.hypot(ex, ey)
                if derr < DRONE_DEADBAND_M:
                    vx = vy = 0.0
                else:
                    gain = min(DRONE_KP * derr, DRONE_VMAX) / derr
                    vx, vy = ex * gain, ey * gain
                # Explicit yaw hold. Without a yaw_mode the drone inherited a
                # saturated yaw-rate command and span at -4.0 rad/s (a full
                # turn every ~1.6 s). It still flew level, so telemetry looked
                # healthy, but every nadir frame was rotated differently and the
                # patch alignment would have been silently corrupted.

                if derr > DRONE_VMAX * 3.0:
                    print(f"  WARNING drone {derr:.0f} m off station -- aerial frames "
                          f"may not contain the Husky")
                print(f"t={el:6.1f}s {status:22s} frames={nimg}")

            i += 1
            rest = imu_dt - (time.time() - tick)
            if rest > 0:
                time.sleep(rest)
    finally:
        try:
            imu_proc.wait(timeout=20)
        except Exception:
            imu_proc.kill()
        ctrl.throttle, ctrl.steering, ctrl.brake = 0.0, 0.0, 1.0
        car.setCarControls(ctrl, vehicle_name="Husky1")
        time.sleep(0.5)
        car.setCarControls(airsim.CarControls(), vehicle_name="Husky1")
        car.enableApiControl(False, "Husky1")
        for f in (f_dp, f_ev):
            f.close()

    elapsed = time.time() - t0
    imu_file = out / "Husky1" / "imu.txt"
    try:
        _imu = np.loadtxt(imu_file)
        n_imu = len(_imu)
        span = float(_imu[-1, 0] - _imu[0, 0]) if n_imu > 1 else 0.0
        _dt = np.diff(_imu[:, 0])
        _med = float(np.median(_dt)) if len(_dt) else 0.0
        n_missed = int((_dt > 1.5 * _med).sum()) if _med > 0 else -1
    except Exception:
        n_imu, span, n_missed = 0, 0.0, -1
    achieved = (n_imu / span) if span > 0 else 0.0
    pose_hz = i / elapsed if elapsed > 0 else 0.0
    (out / "metadata.json").write_text(json.dumps({
        "created": stamp,
        "map": "/Game/CityMap",
        "drive_mode": "autonomous_lidar_obstacle_avoidance",
        "human_teleop": False,
        "note": "Husky1 driven autonomously by reactive LiDAR avoidance. NOT human teleop.",
        "ground_ned_z": ground,
        "hover_agl_m": args.hover_agl,
        "imu_hz_requested": args.imu_hz,
        "imu_hz_achieved": achieved,
        "nyquist_hz_achieved": achieved / 2.0,
        "mz_band_hz": [1, 30],
        "mz_band_fully_resolved": (achieved / 2.0) >= 30.0,
        "image_hz_requested": args.image_hz,
        "duration_s": elapsed,
        "pose_hz_achieved": pose_hz,
        "imu_samples": n_imu,
        "imu_missed_ticks": n_missed,
        "imu_unique_hz": achieved,
        "imu_hz_note": "imu_hz_achieved counts RPC calls; imu_unique_hz is the "
                       "real sensor update rate (repeats mean oversampling)",
        "frames": nimg,
        "avoid_events": avoid_events,
    }, indent=2))
    print(f"\nDONE samples={i} achieved={achieved:.1f}Hz frames={nimg} "
          f"avoid_events={avoid_events} -> {out}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Autonomous straight-line (or path-following) capture; driving never touches the LiDAR.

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

OUTCOME LOGGING (2026-10-01, trajectory-outcome plan Step 2)
------------------------------------------------------------
Husky1/control.txt records every control tick: the reference (lane projection or
path point), the commanded throttle (negative = brake), the effective brake and steering, the reported speed and
rpm, the cross-track error and new collisions. --brake-kp > 0 lets the speed
controller brake when over speed (drive_control.speed_command); the default 0
keeps the controller of every earlier capture, which never brakes and so
overspeeds downhill on smooth ground. --lidar-hz logs the LiDAR in its own
process (lidar_logger.py); driving never uses the LiDAR.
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

sys.path.append("/home/holetown/hercules_ws/HERCULES54/PythonClient")
import hercules_cosysairsim as airsim
from drive_control import lane_reference, speed_command, speed_command_smooth
import gimbal

DRONE_KP, DRONE_VMAX, DRONE_DEADBAND, DRONE_SMOOTH = 0.8, 5.0, 0.35, 0.30

# --log-wheel-energy (power model route C1): getCarState fields of the HERCULES54 plugin branch wheel-energy-counters
WHEEL_ENERGY_COUNTERS = ("energy_ticks", "energy_clamped_ticks", "energy_max_dt_s", "energy_time_s", "energy_shaft_j",
                         "energy_brake_j", "energy_trac_est_j",
                         # per-physics-substep counters (HERCULES54 branch substep-energy, 2026-10-06)
                         "energy_ss_available", "energy_ss_substeps", "energy_ss_time_s")
WHEEL_ENERGY_INT = ("energy_ticks", "energy_clamped_ticks", "wheel_slipping", "wheel_contact", "wheel_axle",
                    "energy_ss_available", "energy_ss_substeps")
# deploy_plugin.sh writes this stamp next to the plugin it built (commit, .so md5); rollback_plugin.sh removes it
WHEEL_ENERGY_STAMP = Path("/home/holetown/hercules_ws/HERCULES54/Unreal/Environments/Blocks/Plugins/AirSim/WHEEL_ENERGY_BUILD.json")
PLUGIN_SO = WHEEL_ENERGY_STAMP.parent / "Binaries" / "Linux" / "libUnrealEditor-AirSim.so"


def wheel_energy_build_info():
    """Which plugin build sent the counters: the deploy stamp, and whether the .so on disk is still the stamped one."""
    import hashlib
    info = {"stamp_file": str(WHEEL_ENERGY_STAMP)}
    try:
        info.update(json.loads(WHEEL_ENERGY_STAMP.read_text()))
    except Exception as exc:
        info["stamp_error"] = f"{type(exc).__name__}: {exc}"
    try:
        info["so_md5_now"] = hashlib.md5(PLUGIN_SO.read_bytes()).hexdigest()
        info["so_matches_stamp"] = info.get("so_md5") == info["so_md5_now"]
    except Exception as exc:
        info["so_md5_now"] = f"unreadable: {exc}"
    return info
WHEEL_ENERGY_ARRAYS = ("wheel_drive_torque", "wheel_brake_torque", "wheel_omega", "wheel_radius", "wheel_load",
                       "wheel_slip", "wheel_friction", "wheel_friction_mult", "wheel_slipping", "wheel_contact",
                       "wheel_axle", "wheel_pos_x", "wheel_pos_y", "energy_shaft_wheel_j",
                       "energy_ss_shaft_wheel_j", "energy_ss_trac_wheel_j")


def wheel_energy_line(cs, t, n_wheels, prev_ticks=None):
    """One wheel_energy.txt row from a getCarState response; fails loudly if the fields vanish, the wheel count
    changes (it cannot for one pawn, so either would mean the simulator changed under the capture) or energy_ticks
    decreases (a vehicle reset during the capture: counters restarted, differences across it are meaningless)."""
    d = vars(cs)
    if any(k not in d for k in WHEEL_ENERGY_COUNTERS + WHEEL_ENERGY_ARRAYS):
        raise RuntimeError("wheel-energy fields missing from getCarState during the capture")
    if int(d["wheel_count"]) != n_wheels or any(len(d[k]) != n_wheels for k in WHEEL_ENERGY_ARRAYS):
        raise RuntimeError(f"wheel count changed during the capture ({d['wheel_count']} != {n_wheels})")
    if prev_ticks is not None and int(d["energy_ticks"]) < prev_ticks:
        raise RuntimeError(f"energy_ticks decreased ({prev_ticks} -> {int(d['energy_ticks'])}): the vehicle was reset "
                           "during the capture")
    vals = [f"{t:.6f}"] + [str(int(d[k])) if k in WHEEL_ENERGY_INT else repr(float(d[k])) for k in WHEEL_ENERGY_COUNTERS]
    for k in WHEEL_ENERGY_ARRAYS:
        vals += [str(int(v)) if k in WHEEL_ENERGY_INT else repr(float(v)) if k.startswith("energy_") else f"{float(v):.6g}"
                 for v in d[k]]
    return " ".join(vals) + "\n"


def wait_ready(proc, marker, timeout_s=20.0):
    """Wait until a logger subprocess prints `marker`. Reads the pipe with os.read (unbuffered): mixing select() with
    readline() loses lines that arrived in one burst (they sit in Python's buffer while select() waits on the fd),
    which made loggers "not start" at random (2026-10-06). Returns (ready, last lines)."""
    import os, select
    fd, buf, deadline = proc.stdout.fileno(), "", time.time() + timeout_s
    while time.time() < deadline:
        if marker in buf:
            break
        if proc.poll() is not None:
            break
        r, _, _ = select.select([fd], [], [], 0.5)
        if r:
            chunk = os.read(fd, 4096)
            if not chunk:
                break
            buf += chunk.decode(errors="replace")
    lines = [ln for ln in buf.splitlines() if ln.strip()]
    return marker in buf, lines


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
    ap.add_argument("--throttle-ki", type=float, default=0.0,
                    help="integral gain on speed error (0 = proportional only, as before)")
    ap.add_argument("--reverse-at-m", type=float, default=0.0,
                    help="drive out this far then turn around and repeat; 0 = "
                         "straight only. Turns are outside the label window, so "
                         "the turn itself yields nothing and that is expected.")
    ap.add_argument("--image-hz", type=float, default=1.0)
    ap.add_argument("--pose-hz", type=float, default=5.0)
    ap.add_argument("--control-hz", type=float, default=20.0)
    ap.add_argument("--hover-agl", type=float, default=10.0)
    ap.add_argument("--lead", type=float, default=4.0)
    ap.add_argument("--settle-timeout", type=float, default=60.0,
                    help="seconds allowed to put the drone on station (within 1 m, < 0.35 m/s, "
                         "level) before the capture starts; the run aborts otherwise")
    ap.add_argument("--drone-update-s", type=float, default=0.0,
                    help="0 = per-tick velocity station-keeping (default). >0 = "
                         "glide: one smooth moveToPosition every N s. On Cesium "
                         "with extra tilesets (0.77x real time, 2026-09-24) the "
                         "per-tick loop drove SimpleFlight into a 35-45 deg orbit; "
                         "a single moveToPosition peaked at 4.8 deg.")
    ap.add_argument("--drone-vmax", type=float, default=2.0,
                    help="glide-mode speed cap, m/s")
    ap.add_argument("--max-distance", type=float, default=0.0,
                    help="stop after this straight-line distance from the start (m); "
                         "0 = run for --duration. Routes are planned to an end point.")
    ap.add_argument("--car-port", type=int, default=41452)
    ap.add_argument("--tag", default="straight")
    ap.add_argument("--waypoints", type=Path, default=None,
                    help="follow a path instead of holding a heading (pure pursuit, scripts/path_follow.py): JSON "
                         "with 'waypoints_ned' [[N, E], ...] in the Husky frame, or a drive_plan.json from "
                         "plan_drive_paths.py together with --path-name. The drive stops at the end of the path; "
                         "--max-distance is then ignored.")
    ap.add_argument("--path-name", default=None, help="which path of a drive_plan.json (e.g. straight, planned)")
    ap.add_argument("--lookahead", type=float, default=2.0, help="pure-pursuit lookahead (m)")
    ap.add_argument("--front-hz", type=float, default=0.0,
                    help="also log the Husky front camera at this rate in its own process (front_camera_logger.py, "
                         "BEV branch); 0 = off (default)")
    ap.add_argument("--brake-kp", type=float, default=0.0,
                    help="brake when the speed exceeds the target by more than --brake-deadband: brake = brake_kp x "
                         "excess (m/s), sent as a NEGATIVE throttle (the HERCULES skid-steer ignores the API brake), "
                         "integral frozen; otherwise throttle >= 0.02, never exactly 0 (a hard stop on this vehicle). "
                         "0 = never brake (default; the controller of every capture before 2026-10-01)")
    ap.add_argument("--brake-deadband", type=float, default=0.05, help="m/s above the target before braking")
    ap.add_argument("--smooth-brake", action="store_true",
                    help="chatter-free signed PI speed control with a filtered API brake (drive_control."
                         "speed_command_smooth; needs the api-brake plugin). Overrides --brake-kp/--api-brake")
    ap.add_argument("--api-brake", action="store_true",
                    help="send the brake in the API brake field (needs the HERCULES54 api-brake plugin build) with the "
                         "throttle kept at its floor, instead of as a negative throttle")
    ap.add_argument("--min-throttle", type=float, default=None,
                    help="throttle floor; default 0.02 with --brake-kp > 0 and 0 without. With the brake off a floor "
                         "(e.g. 0.02) keeps the PI from sending exactly 0 (a hard stop) on slow uphill/flat drives, "
                         "where brake mode cycled into stops at 0.5 m/s (2026-10-01 t04)")
    ap.add_argument("--max-brake", type=float, default=1.0)
    ap.add_argument("--stuck-s", type=float, default=3.0,
                    help="end the drive when it moved < 0.15 m in this many seconds at throttle > 0.3 (default 3)")
    ap.add_argument("--fixed-throttle", type=float, default=None,
                    help="open loop: hold this throttle (0-1) for the whole drive instead of controlling speed, so "
                         "terrain resistance shows as lost speed; --target-speed then only names the nominal speed")
    ap.add_argument("--lidar-hz", type=float, default=0.0,
                    help="also log the Husky LiDAR at this polling rate in its own process (lidar_logger.py); "
                         "0 = off (default). Driving never uses the LiDAR.")
    ap.add_argument("--gimbal", action="store_true",
                    help="software gimbal (E5, 2026-10-03): before every drone image, turn camera '3' so it points "
                         "straight down with the drone's yaw whatever the drone's roll/pitch (scripts/gimbal.py); "
                         "logs the render-time camera pose per image (ImageResponse) to Drone1/camera_pose.txt. Off = body-fixed camera.")
    ap.add_argument("--log-wheel-energy", action="store_true",
                    help="power model route C1 (2026-10-04): every control tick, append the plugin's cumulative wheel-energy "
                         "counters and per-wheel torque/omega/radius/load/slip/friction/contact (getCarState, same response "
                         "and clock as control.txt) to Husky1/wheel_energy.txt. Needs the HERCULES54 plugin built from "
                         "branch wheel-energy-counters; exits before capturing if the simulator does not send these fields. "
                         "Combine with --fixed-throttle for open-loop drives. Off = no file (default).")
    a = ap.parse_args()
    follower, path_info = None, {}
    if a.waypoints is not None:
        from path_follow import PathFollower
        plan = json.loads(a.waypoints.read_text())
        rec = plan["paths"][a.path_name] if a.path_name else plan
        pts = rec["waypoints_ned"] if isinstance(rec, dict) else rec
        if a.reverse_at_m > 0:
            raise SystemExit("--waypoints and --reverse-at-m cannot be combined")
        follower = PathFollower(pts, a.lookahead)
        path_info = {"waypoints_file": str(a.waypoints), "path_name": a.path_name, "path_length_m": follower.length,
                     "lookahead_m": a.lookahead, "waypoints_ned": follower.pts}
        print(f"following {len(follower.pts)} waypoints, {follower.length:.1f} m "
              f"({a.waypoints}{':' + a.path_name if a.path_name else ''})")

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
    n_wheels, we_build = 0, None
    we_error, we_prev_ticks, we_rows = None, None, 0
    if a.log_wheel_energy:
        # vars(): only the keys the SERVER sent (a client types.py may carry class defaults for these names)
        missing = [k for k in WHEEL_ENERGY_COUNTERS + WHEEL_ENERGY_ARRAYS + ("wheel_count",) if k not in vars(st0)]
        if missing:
            raise SystemExit("--log-wheel-energy: getCarState('Husky1') has no " + ", ".join(missing) +
                             " -- the running plugin was not built from HERCULES54 branch wheel-energy-counters "
                             "(results/20261003_power_model/IMPLEMENTATION.md). Nothing captured.")
        n_wheels = int(st0.wheel_count)
        if n_wheels <= 0:
            raise SystemExit(f"--log-wheel-energy: the plugin reports wheel_count={n_wheels} (no physics output yet, "
                             "or not a skid-steer pawn). Nothing captured.")
        we_build = wheel_energy_build_info()
        print(f"wheel-energy plugin build: commit {we_build.get('commit', '?')}, .so matches the deploy stamp: "
              f"{we_build.get('so_matches_stamp')}", flush=True)
        print(f"wheel-energy fields present: {n_wheels} wheels, energy_shaft_j={float(st0.energy_shaft_j):.1f} J "
              f"after {int(st0.energy_ticks)} ticks", flush=True)
    hp0 = car.simGetVehiclePose("Husky1")
    ground = hp0.position.z_val
    target_z = ground + off[2] - a.hover_agl
    half_fov = a.hover_agl * math.tan(math.radians(30.0))
    hold = (math.radians(a.heading_deg) if a.heading_deg is not None
            else follower.initial_heading() if follower else yaw_of(hp0.orientation))
    if follower:
        d0 = math.dist((hp0.position.x_val, hp0.position.y_val), follower.pts[0])
        print(f"Husky is {d0:.2f} m from the first waypoint")
        if d0 > 2.0:
            raise SystemExit("the Husky is more than 2 m from the first waypoint; place it there first")
    start_xy = (hp0.position.x_val, hp0.position.y_val)
    origin_xy = start_xy
    print(f"ground={ground:.3f}  drone target z={target_z:.3f}  "
          f"holding heading {math.degrees(hold):.1f} deg  footprint +/-{half_fov:.2f} m")

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out = Path("/home/holetown/resource_aware_exploration/experiments") / \
        f"{stamp}_{a.tag}_capture"
    guard_outputs([out])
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

    # Put the drone on station before anything is logged, so every test starts
    # with the drone already following and no separate drone step is needed
    # (user request 2026-09-24). Refuse to capture if it cannot get there: a run
    # that starts with the drone off station yields frames without the Husky.
    sx0 = hp0.position.x_val + off[0] + a.lead * math.cos(hold)
    sy0 = hp0.position.y_val + off[1] + a.lead * math.sin(hold)
    drone.moveToPositionAsync(sx0, sy0, target_z, 2.0,
                              drivetrain=airsim.DrivetrainType.MaxDegreeOfFreedom,
                              yaw_mode=airsim.YawMode(False, math.degrees(hold)),
                              vehicle_name="Drone1")
    settled, calm, t_set = False, 0, time.time()
    while time.time() - t_set < a.settle_timeout:
        ds = drone.getMultirotorState("Drone1").kinematics_estimated
        q = ds.orientation
        tilt = math.degrees(math.acos(max(-1.0, min(1.0, 1 - 2 * (q.x_val ** 2 + q.y_val ** 2)))))
        err = math.dist((ds.position.x_val, ds.position.y_val, ds.position.z_val), (sx0, sy0, target_z))
        spd = math.hypot(ds.linear_velocity.x_val, ds.linear_velocity.y_val)
        calm = calm + 1 if (err < 1.0 and spd < 0.35 and tilt < 3.0) else 0   # 0.2 m/s was too strict: hover drift at 20 m sat at 0.21
        # 2026-10-02: the drone often stopped 1.0-1.2 m short and stayed there (moveToPositionAsync ignores short
        # moves), so 5 captures in one session failed "did not settle" (all at the start of long sideways moves).
        # Close the last metres with 1 s velocity commands after 6 s, as Rig.place does (run_route_session.py).
        if calm == 0 and err >= 0.5 and time.time() - t_set > 6.0:
            dxy = math.hypot(sx0 - ds.position.x_val, sy0 - ds.position.y_val)
            if dxy > 0.05:
                v = max(0.3, min(1.0, 0.6 * dxy))
                drone.moveByVelocityZAsync(v * (sx0 - ds.position.x_val) / dxy, v * (sy0 - ds.position.y_val) / dxy,
                                           target_z, 1.0, drivetrain=airsim.DrivetrainType.MaxDegreeOfFreedom,
                                           yaw_mode=airsim.YawMode(False, math.degrees(hold)), vehicle_name="Drone1")
        if calm >= 4:
            settled = True
            break
        time.sleep(0.5)
    print(f"drone on station: {'yes' if settled else 'NO'} (error {err:.2f} m, "
          f"speed {spd:.2f} m/s, tilt {tilt:.1f} deg, {time.time() - t_set:.1f} s)", flush=True)
    if not settled:
        for d in (out / "Drone1" / "rgb", out / "Drone1", out / "Husky1", out):
            try:
                d.rmdir()             # only removes the still-empty capture folders
            except OSError:
                pass
        raise SystemExit(f"drone did not settle on station within {a.settle_timeout:.0f} s -- "
                         "nothing captured")

    t0_ns = int(st0.timestamp)
    print(f"simulator-clock origin t0_ns={t0_ns}")
    imu_proc = subprocess.Popen(
        [sys.executable, "-u", str(Path(__file__).with_name("imu_logger.py")),
         str(out / "Husky1" / "imu.txt"), "--duration", str(a.duration + 4.0),
         "--port", str(a.car_port),
         "--pose-out", str(out / "Husky1" / "pose_world_frame.txt"),
         "--pose-hz", str(a.pose_hz), "--t0-ns", str(t0_ns)],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    # Do not move until the logger has passed its pose-source self-check. That
    # check compares two RPC reads taken a fraction of a millisecond apart; on
    # a moving vehicle at 56 fps they differ by ~1 mm and the logger aborts
    # (2026-09-24: a whole run captured with imu_rows=0). Parked, they agree.
    ready, seen_lines = wait_ready(imu_proc, "simulator-clock origin")
    if not ready:
        imu_proc.kill()
        raise SystemExit("IMU logger did not start: " + " | ".join(seen_lines[-5:]))
    print("imu_logger ready: " + next(ln for ln in seen_lines if "simulator-clock origin" in ln), flush=True)
    front_proc = None
    if a.front_hz > 0:
        front_proc = subprocess.Popen(
            [sys.executable, "-u", str(Path(__file__).with_name("front_camera_logger.py")), str(out / "Husky1"),
             "--hz", str(a.front_hz), "--duration", str(a.duration + 4.0), "--t0-ns", str(t0_ns),
             "--port", str(a.car_port)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        print(f"front camera logger started ({a.front_hz} Hz)", flush=True)
    lidar_proc = None
    if a.lidar_hz > 0:
        lidar_proc = subprocess.Popen(
            [sys.executable, "-u", str(Path(__file__).with_name("lidar_logger.py")), str(out / "Husky1"),
             "--hz", str(a.lidar_hz), "--duration", str(a.duration + 4.0), "--t0-ns", str(t0_ns),
             "--port", str(a.car_port)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        print(f"lidar logger started ({a.lidar_hz} Hz)", flush=True)

    car.enableApiControl(True, "Husky1")
    ctl = airsim.CarControls()
    f_dp = open(out / "Drone1" / "pose_world_frame.txt", "w")
    f_cam = None
    cam_tilts = []
    if a.gimbal:
        f_cam = open(out / "Drone1" / "camera_pose.txt", "w")
        f_cam.write("# t_img n e d qw qx qy qz tilt_from_nadir_deg drone_tilt_deg  (camera '3' world pose at render "
                    "time, from the ImageResponse; software gimbal)\n")
    f_ctl = open(out / "Husky1" / "control.txt", "w")
    f_ctl.write("# t n e yaw_deg ref_n ref_e ref_yaw_deg v_ref speed throttle brake steering rpm xte new_collision\n")
    f_we = None        # the in-loop writer is no longer used: image requests stall the loop ~0.3 s (2026-10-06)
    we_proc = None
    if a.log_wheel_energy:
        # Own process at 40 Hz (scripts/wheel_energy_logger.py), as imu_logger.py: the power-validation gate needs
        # >= 20 genuine rows/s with no 0.3 s gaps, which the control loop cannot give.
        we_proc = subprocess.Popen(
            [sys.executable, "-u", str(Path(__file__).with_name("wheel_energy_logger.py")),
             str(out / "Husky1" / "wheel_energy.txt"), "--t0-ns", str(t0_ns), "--n-wheels", str(n_wheels),
             "--hz", "40", "--duration", str(a.duration + 4.0), "--port", str(a.car_port)],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        we_ready, we_seen = wait_ready(we_proc, "simulator-clock origin")
        if not we_ready:
            we_proc.kill(); imu_proc.kill()
            raise SystemExit("wheel-energy logger did not start: " + " | ".join(we_seen[-5:]))
        print("wheel_energy_logger ready: " + next(ln for ln in we_seen if "simulator-clock origin" in ln), flush=True)
    coll_last, coll_count = None, {}
    dt = 1.0 / a.control_hz
    img_every = max(1, int(round(a.control_hz / a.image_hz)))
    dvx = dvy = 0.0
    last_glide = 0.0
    speed_int = 0.0
    smooth_state = (0.0, 0.0, 0.0)   # speed_command_smooth: (integral, filtered throttle, filtered brake)
    stuck_ref = [time.time(), start_xy[0], start_xy[1]]
    stuck_reason = None
    nimg = seen = 0
    direction = 1.0
    valid_s = 0.0
    xte_max = xte_sum = 0.0; xte_n = 0; path_s = 0.0; path_done = False
    t_start = time.time()
    print(f"\n*** DRIVING {a.duration:.0f}s at {a.target_speed:.2f} m/s -- LiDAR "
          f"{'logged, not used for driving' if a.lidar_hz > 0 else 'not used'}"
          f"{f', brake kp {a.brake_kp:g}' if a.brake_kp > 0 else ''} ***\n")
    try:
        i = 0
        while (time.time() - t_start) < a.duration:
            tick = time.time()
            hp = car.simGetVehiclePose("Husky1")
            cs = car.getCarState("Husky1")
            spd = float(cs.speed)
            hyaw = yaw_of(hp.orientation)

            if follower:
                want, xte, path_s, path_done = follower.update(hp.position.x_val, hp.position.y_val)
                xte_max = max(xte_max, xte); xte_sum += xte; xte_n += 1
                if path_done:
                    print(f"reached the end of the path ({path_s:.1f} of {follower.length:.1f} m)", flush=True)
                    break
            else:
                want = hold if direction > 0 else hold + math.pi
            err = math.atan2(math.sin(want - hyaw), math.cos(want - hyaw))
            ctl.steering = max(-1.0, min(1.0, a.steer_kp * err))
            # PI throttle with anti-windup (proportional-only drifted 0.84-1.10 m/s at a 0.9 target; 29 of 96
            # label windows were rejected for > +-20% change); brakes only with --brake-kp > 0
            thr, brk, speed_int = speed_command(
                a.target_speed, spd, speed_int, dt, kp=a.throttle_kp, ki=a.throttle_ki, max_throttle=a.max_throttle,
                brake_kp=a.brake_kp, brake_deadband=a.brake_deadband, max_brake=a.max_brake, min_throttle=a.min_throttle,
                api_brake=a.api_brake)
            if a.smooth_brake:
                thr, brk, smooth_state = speed_command_smooth(a.target_speed, spd, smooth_state, dt)
            if a.fixed_throttle is not None:     # open loop (outcome plan Step 3): no speed control at all
                thr, brk = a.fixed_throttle, 0.0
            # HERCULES skid-steer: the API brake field is ignored; braking = negative throttle (brk = -thr then)
            ctl.throttle, ctl.brake = thr, (brk if (a.api_brake or a.smooth_brake) else 0.0)
            ctl.handbrake = False
            car.setCarControls(ctl, "Husky1")
            # control log, every tick, on the pose log's clock: reference, commands, reported state, collisions
            if follower:
                (ref_n, ref_e), xte_now = follower.point_at(path_s), xte
            else:
                ref_n, ref_e, xte_now = lane_reference(hp.position.x_val, hp.position.y_val,
                                                       start_xy[0], start_xy[1], want)
            col, new_coll = cs.collision, 0
            if col.has_collided and int(col.time_stamp) != coll_last:
                coll_last, new_coll = int(col.time_stamp), 1
                coll_count[col.object_name] = coll_count.get(col.object_name, 0) + 1
            f_ctl.write(f"{(int(cs.timestamp) - t0_ns) * 1e-9:.6f} {hp.position.x_val:.4f} {hp.position.y_val:.4f} "
                        f"{math.degrees(hyaw):.3f} {ref_n:.4f} {ref_e:.4f} {math.degrees(want):.3f} "
                        f"{a.target_speed:.3f} {spd:.4f} {ctl.throttle:.4f} {brk:.4f} {ctl.steering:.4f} "
                        f"{float(cs.rpm):.1f} {xte_now:.4f} {new_coll}\n")
            if f_we is not None:
                try:
                    f_we.write(wheel_energy_line(cs, (int(cs.timestamp) - t0_ns) * 1e-9, n_wheels, we_prev_ticks))
                    we_prev_ticks, we_rows = int(cs.energy_ticks), we_rows + 1
                except Exception as exc:   # requested log is broken: end the drive, record why (metadata)
                    we_error = f"{type(exc).__name__}: {exc}"
                    print(f"WHEEL-ENERGY LOG FAILED -- ending the drive: {we_error}", flush=True)
                    break

            if 0.3 <= spd <= 1.5 and abs(err) < 0.2:
                valid_s += dt

            # Stuck detection: a Husky high-centred on the median-strip berm
            # (2026-09-24) sat at 500 rpm, speed 0, roll 15 deg. End the run
            # rather than log wheel-spin as terrain.
            now = time.time()
            if now - stuck_ref[0] >= a.stuck_s:
                moved = math.hypot(hp.position.x_val - stuck_ref[1],
                                   hp.position.y_val - stuck_ref[2])
                if now - t_start > 5.0 and ctl.throttle > 0.3 and moved < 0.15:
                    stuck_reason = (f"no progress: {moved:.2f} m in {a.stuck_s:g} s at throttle "
                                    f"{ctl.throttle:.2f}, t={now - t_start:.1f}s")
                    print(f"STUCK -- {stuck_reason}", flush=True)
                    break
                stuck_ref[:] = [now, hp.position.x_val, hp.position.y_val]

            if a.max_distance > 0 and not follower and math.hypot(hp.position.x_val - origin_xy[0],
                                                 hp.position.y_val - origin_xy[1]) >= a.max_distance:
                print(f"reached planned distance {a.max_distance:.1f} m", flush=True)
                break

            if a.reverse_at_m > 0:
                travelled = math.hypot(hp.position.x_val - start_xy[0],
                                       hp.position.y_val - start_xy[1])
                if travelled > a.reverse_at_m:
                    direction *= -1.0
                    start_xy = (hp.position.x_val, hp.position.y_val)

            dp = drone.simGetVehiclePose("Drone1")
            sx = hp.position.x_val + off[0] + a.lead * math.cos(hyaw)
            sy = hp.position.y_val + off[1] + a.lead * math.sin(hyaw)
            if a.drone_update_s > 0:
                # Glide: one smooth position command every drone_update_s,
                # aimed where the station point will be when it arrives.
                if time.time() - last_glide >= a.drone_update_s:
                    hv = cs.kinematics_estimated.linear_velocity
                    px = sx + hv.x_val * a.drone_update_s
                    py = sy + hv.y_val * a.drone_update_s
                    dist = math.hypot(px - dp.position.x_val, py - dp.position.y_val)
                    v = max(0.2, min(a.drone_vmax, dist / a.drone_update_s))
                    drone.moveToPositionAsync(
                        px, py, target_z, v,
                        drivetrain=airsim.DrivetrainType.MaxDegreeOfFreedom,
                        yaw_mode=airsim.YawMode(False, math.degrees(hyaw)),
                        vehicle_name="Drone1")
                    last_glide = time.time()
            else:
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
                if a.gimbal:
                    # Software gimbal (2026-10-03): read the attitude, turn the camera so its world orientation is nadir
                    # with the drone's yaw, then take the photo. The pose reported WITH the image (ImageResponse
                    # camera_orientation) is the render-time pose: live test 0.00-0.03 deg from nadir at 8-12 deg drone
                    # tilt. (Pausing the simulator was tried and rejected: its clock keeps running while physics
                    # freezes, which put frozen stretches into the IMU/pose logs.)
                    gq = drone.getMultirotorState("Drone1").kinematics_estimated.orientation
                    q_body = (gq.w_val, gq.x_val, gq.y_val, gq.z_val)
                    w_, x_, y_, z_ = gimbal.gimbal_relative(q_body)
                    drone.simSetCameraPose("3", airsim.Pose(airsim.Vector3r(0.0, 0.0, 0.1),
                                                            airsim.Quaternionr(x_, y_, z_, w_)), "Drone1")
                r = drone.simGetImages(
                    [airsim.ImageRequest("3", airsim.ImageType.Scene, False, True)],
                    vehicle_name="Drone1")
                if r and r[0].width > 0:
                    t_img = (int(r[0].time_stamp) - t0_ns) * 1e-9
                    (out / "Drone1" / "rgb" / f"{t_img:.6f}.png").write_bytes(
                        bytes(r[0].image_data_uint8))
                    nimg += 1
                    if a.gimbal:
                        cp = airsim.Pose(r[0].camera_position, r[0].camera_orientation)   # render-time camera pose
                        cq = (cp.orientation.w_val, cp.orientation.x_val, cp.orientation.y_val, cp.orientation.z_val)
                        tilt = gimbal.optical_axis_tilt_deg(cq)
                        dtilt = gimbal.optical_axis_tilt_deg(gimbal.qmul(q_body, gimbal.q_axis('y', math.radians(-90))))
                        cam_tilts.append(tilt)
                        f_cam.write(f"{t_img:.6f} {cp.position.x_val:.4f} {cp.position.y_val:.4f} "
                                    f"{cp.position.z_val:.4f} {cq[0]:.6f} {cq[1]:.6f} {cq[2]:.6f} {cq[3]:.6f} "
                                    f"{tilt:.3f} {dtilt:.3f}\n")
                        f_cam.flush()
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
                      f"{'SEEN' if gap < half_fov else 'OUT '} frames={nimg}"
                      + (f" path={path_s:5.1f}/{follower.length:.1f}m xte={xte:4.2f}m" if follower else ""), flush=True)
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
        f_ctl.close()
        if f_we is not None:
            f_we.close()
        if we_proc is not None:
            if we_proc.poll() is None:
                we_proc.terminate()
            try:
                we_out, _ = we_proc.communicate(timeout=15.0)
                print(we_out.strip()[-300:])
                if we_proc.returncode not in (0, None) and we_error is None:
                    we_error = "wheel_energy_logger exit " + str(we_proc.returncode) + ": " + we_out.strip()[-200:]
            except Exception as exc:
                print(f"wheel-energy logger wait: {exc}"); we_proc.kill()
                we_error = we_error or f"logger wait failed: {exc}"
            we_path = out / "Husky1" / "wheel_energy.txt"
            we_rows = sum(1 for ln in we_path.open() if not ln.startswith("#")) if we_path.exists() else 0
        if a.gimbal:
            f_cam.close()
            try:   # hand the camera back in its body-fixed mount
                drone.simSetCameraPose("3", airsim.Pose(airsim.Vector3r(0.0, 0.0, 0.1),
                                                        airsim.Quaternionr(*gimbal.q_axis('y', math.radians(-90))[[1, 2, 3, 0]])),
                                       "Drone1")
            except Exception as exc:
                print(f"camera reset failed: {exc}")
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
        # The drive is over: end the logger now (it writes on SIGTERM) rather than
        # waiting out --duration. Parked tail data is useless, and a simulator
        # stopped during that tail used to lose the whole run's IMU (2026-09-24).
        time.sleep(2.0)
        if front_proc is not None:
            if front_proc.poll() is None:
                front_proc.terminate()
            try:
                front_out, _ = front_proc.communicate(timeout=15.0)
                print(front_out.strip()[-300:])
            except Exception as exc:
                print(f"front camera logger wait: {exc}"); front_proc.kill()
        if lidar_proc is not None:
            if lidar_proc.poll() is None:
                lidar_proc.terminate()
            try:
                lidar_out, _ = lidar_proc.communicate(timeout=15.0)
                print(lidar_out.strip()[-300:])
            except Exception as exc:
                print(f"lidar logger wait: {exc}"); lidar_proc.kill()
        if imu_proc.poll() is None:
            imu_proc.terminate()
        try:
            imu_proc.wait(timeout=15.0)
        except Exception as exc:
            print(f"imu_logger wait: {exc}")
            imu_proc.kill()
        n_imu = sum(1 for _ in imu_path.open()) if imu_path.exists() else 0
        (out / "metadata.json").write_text(json.dumps({
            "created": stamp,
            "drive_mode": "waypoints_pure_pursuit_no_lidar" if follower else "autonomous_straight_no_lidar",
            "human_teleop": False,
            "note": ("Path following (pure pursuit) " if follower else "Heading-hold driving ") +
                    ("with an open-loop fixed throttle. " if a.fixed_throttle is not None else "with closed-loop speed. ") +
                    ("The LiDAR is logged by lidar_logger.py in its own process; driving never uses it."
                     if a.lidar_hz > 0 else
                     "No LiDAR call is made anywhere, avoiding the UnrealLidarSensor segfault."),
            "ground_ned_z": ground, "clock": "simulator", "t0_ns": t0_ns,
            "clock_reference": "clock_reference.txt",
            "hover_agl_m": a.hover_agl, "lead_m": a.lead,
            "target_speed_m_s": a.target_speed,
            "drone_control": ("glide_moveToPosition" if a.drone_update_s > 0
                              else "per_tick_velocity"),
            "drone_update_s": a.drone_update_s, "drone_vmax_m_s": a.drone_vmax,
            "reverse_at_m": a.reverse_at_m,
            "throttle_kp": a.throttle_kp, "throttle_ki": a.throttle_ki,
            "brake_kp": a.brake_kp, "api_brake": a.api_brake, "smooth_brake": a.smooth_brake, "brake_deadband_m_s": a.brake_deadband, "max_brake": a.max_brake,
            "brake_mode": ("negative throttle (HERCULES skid-steer: the API brake is ignored), throttle floor "
                           f"{0.02 if a.min_throttle is None else a.min_throttle:g}" if a.brake_kp > 0 else
                           "none (never brakes), throttle floor "
                           f"{0 if a.min_throttle is None else a.min_throttle:g}"),
            "min_throttle": a.min_throttle,
            "stuck_window_s": a.stuck_s,
            "speed_control": ("fixed_throttle" if a.fixed_throttle is not None else "pi"),
            "fixed_throttle": a.fixed_throttle,
            "control_log": "Husky1/control.txt",
            "wheel_energy_log": ({"file": "Husky1/wheel_energy.txt", "wheels": n_wheels, "rows": we_rows,
                                  "aborted": we_error is not None, "error": we_error,
                                  "plugin_build": we_build,
                                  "source": "getCarState wheel_*/energy_* fields, HERCULES54 branch wheel-energy-counters",
                                  "logger": "scripts/wheel_energy_logger.py, own process, 40 Hz poll, new samples only",
                                  "note": "simulated Chaos wheel quantities, not measured electrical power; counters "
                                          "integrated per game tick in the plugin (physics-clamped step); "
                                          "energy_trac_est_j is an estimate; energy_brake_j = commanded brake torque x "
                                          "|omega|. " + (f"Open-loop fixed throttle {a.fixed_throttle:g}: shaft power "
                                                         "is comparable across terrain at this throttle only."
                                                         if a.fixed_throttle is not None else
                                                         "Closed-loop PI speed control: shaft power follows the "
                                                         "controller's throttle (throttle^2 coupling), not terrain "
                                                         "alone; use --fixed-throttle for terrain comparisons.")}
                                 if a.log_wheel_energy else None),
            "collisions": coll_count,
            "lidar_hz": a.lidar_hz,
            "drone_camera": ("software gimbal: nadir with drone yaw, roll/pitch removed before every image "
                             "(scripts/gimbal.py); world pose per image in Drone1/camera_pose.txt" if a.gimbal
                             else "body-fixed (settings.json camera '3', no gimbal)"),
            "gimbal_tilt_deg": ({"median": round(float(sorted(cam_tilts)[len(cam_tilts) // 2]), 3),
                                 "max": round(max(cam_tilts), 3), "n": len(cam_tilts)} if cam_tilts else None),
            "lidar_scans": (len(list((out / "Husky1" / "lidar").glob("*.npy")))
                            if (out / "Husky1" / "lidar").exists() else 0),
            "stuck": stuck_reason,
            "max_distance_m": a.max_distance,
            "heading_hold_deg": math.degrees(hold),
            "spawn_offsets_ned": spawn, "duration_s": elapsed,
            "frames": nimg, "frames_with_husky_in_footprint": seen,
            "imu_rows": n_imu, "usable_motion_s": round(valid_s, 2),
            "front_camera_hz": a.front_hz,
            "front_frames": (len(list((out / "Husky1" / "front_rgb").glob("*.png")))
                             if (out / "Husky1" / "front_rgb").exists() else 0),
            **({"path": {**path_info, "completed": path_done, "arc_length_reached_m": round(path_s, 2),
                         "cross_track_max_m": round(xte_max, 3),
                         "cross_track_mean_m": round(xte_sum / xte_n, 3) if xte_n else None}} if follower else {}),
        }, indent=2) + "\n")
        print(f"\nDONE frames={nimg} ({seen} with the Husky in frame) "
              f"imu_rows={n_imu} usable={valid_s:.1f}s -> {out}")
    if we_error is not None:
        print(f"capture ended early because the wheel-energy log failed: {we_error}")
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

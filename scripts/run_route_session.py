#!/usr/bin/env python3
"""Drive a set of planned routes, capturing and checking each one.

For every route in order:
  1. plan a transfer from where the Husky is to the route start (A* on the
     top-view planning grid, obstacles inflated, the median-strip berm treated
     as no-go -- the Husky high-centred on it on 2026-09-24),
  2. drive the transfer with the drone gliding along (one smooth position
     command every 2 s; the per-tick loop orbited at 35-45 deg on this map),
  3. turn to the route heading,
  4. capture the route with scripts/drive_straight_capture.py, stopping at the
     planned end (--max-distance) or when stuck,
  5. check the run against the gates of docs/plans/CESIUM_10RUN_TEST_PLAN.md.

A run that fails a gate is kept, marked, and retried once. If the FIRST run
fails, the session stops: a first-run failure is treated as systematic.

Inputs: --grid plan_grid.npz and --routes routes_checked.json written by
scripts/plan_routes_from_topview.py. Both are copied into the session record.
"""

if __package__:
    from .field.output_safety import guard_outputs
else:
    try:
        from field.output_safety import guard_outputs
    except ModuleNotFoundError:  # file-based test imports from the repository root
        from scripts.field.output_safety import guard_outputs
import argparse
import heapq
import json
import math
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np

sys.path.append("/home/holetown/hercules_ws/HERCULES54/PythonClient")
import hercules_cosysairsim as airsim
from drive_control import gate_reported_speed

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
from ml.costmap.feasibility import validate_path_feasibility, require_feasible
PY = "/home/holetown/hercules_ws/herculesvenv/bin/python"
DRONE_OFF = (3.0, 0.0, -1.0)
# median-strip berm, measured on the top view: centreline end points and radius (m)
BERM = ((7.5, -3.5), (29.5, 18.5), 3.5)
# IMU gate: the CPHusky IMU updates once per rendered frame (~42 real updates/s
# on 2026-09-24), so the gate is on GENUINE updates, >= 2.2x the 15 Hz band top.
GATES = {"in_frame_min": 0.90, "tilt_p95_max": 10.0, "speed_ratio_tol": 0.10,
         "imu_updates_per_s_min": 33.0, "label_band_hz": [1.0, 15.0]}


def yaw_of(q):
    return math.atan2(2 * (q.w_val * q.z_val + q.x_val * q.y_val),
                      1 - 2 * (q.y_val ** 2 + q.z_val ** 2))


def seg_dist(p, a, b):
    ax, ay = a; bx, by = b; px, py = p
    t = max(0.0, min(1.0, ((px - ax) * (bx - ax) + (py - ay) * (by - ay)) /
                     ((bx - ax) ** 2 + (by - ay) ** 2)))
    return math.hypot(px - ax - t * (bx - ax), py - ay - t * (by - ay))


class Planner:
    def __init__(self, grid_path, clearance=1.6, step=2):
        g = np.load(grid_path)
        self.n = g["north"][::step]; self.e = g["east"][::step]
        clr = g["clearance"][::step, ::step]
        NN, EE = np.meshgrid(self.n, self.e, indexing="ij")
        berm = np.vectorize(lambda n, e: seg_dist((n, e), BERM[0], BERM[1]) < BERM[2])(NN, EE)
        self.blocked = ~np.isfinite(clr) | (clr < clearance) | berm
        self.res = abs(self.n[1] - self.n[0])

    def cell(self, n, e):
        return (int(round((self.n[0] - n) / self.res)), int(round((e - self.e[0]) / self.res)))

    def world(self, i, j):
        return (float(self.n[0] - i * self.res), float(self.e[0] + j * self.res))

    def free_line(self, a, b):
        L = math.dist(a, b); k = max(2, int(L / (self.res / 2)))
        for t in np.linspace(0, 1, k):
            i, j = self.cell(a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))
            if not (0 <= i < self.blocked.shape[0] and 0 <= j < self.blocked.shape[1]):
                return False
            if self.blocked[i, j]:
                return False
        return True

    def plan(self, start, goal):
        blk = self.blocked.copy()
        for p in (start, goal):
            require_feasible(validate_path_feasibility([self.cell(*p)], np.zeros(blk.shape), blocked=blk))
        s, g = self.cell(*start), self.cell(*goal)
        H, W = blk.shape
        openq = [(0.0, s)]; came = {s: None}; cost = {s: 0.0}
        nbr = [(di, dj, math.hypot(di, dj)) for di in (-1, 0, 1) for dj in (-1, 0, 1) if di or dj]
        while openq:
            _, c = heapq.heappop(openq)
            if c == g:
                break
            for di, dj, w in nbr:
                n = (c[0] + di, c[1] + dj)
                if not (0 <= n[0] < H and 0 <= n[1] < W) or blk[n]:
                    continue
                nc = cost[c] + w
                if nc < cost.get(n, 1e18):
                    cost[n] = nc; came[n] = c
                    heapq.heappush(openq, (nc + math.dist(n, g), n))
        if g not in came:
            return None
        cells = []; c = g
        while c is not None:
            cells.append(c); c = came[c]
        require_feasible(validate_path_feasibility(list(reversed(cells)), np.zeros(blk.shape),
            blocked=blk, expected_start=s, expected_goal=g,
            research_fallback='simulation transit planner; no physical tilt layer'))
        pts = [self.world(*c) for c in reversed(cells)]
        pts[0], pts[-1] = start, goal
        out = [pts[0]]; k = 0                         # line-of-sight shortcutting
        while k < len(pts) - 1:
            j = len(pts) - 1
            while j > k + 1 and not self.free_line(pts[k], pts[j]):
                j -= 1
            out.append(pts[j]); k = j
        return out


class Rig:
    def __init__(self, agl, lead):
        self.car = airsim.CarClient(port=41452, timeout_value=15); self.car.confirmConnection()
        self.drone = airsim.MultirotorClient(port=41451, timeout_value=15); self.drone.confirmConnection()
        self.agl, self.lead = agl, lead
        self.last_glide = 0.0

    def husky(self):
        hp = self.car.simGetVehiclePose("Husky1")
        return hp.position, yaw_of(hp.orientation)

    def glide(self, force=False):
        if not force and time.time() - self.last_glide < 2.0:
            return
        p, yaw = self.husky()
        v = self.car.getCarState("Husky1").kinematics_estimated.linear_velocity
        sx = p.x_val + self.lead * math.cos(yaw) + v.x_val * 2.0 - DRONE_OFF[0]
        sy = p.y_val + self.lead * math.sin(yaw) + v.y_val * 2.0 - DRONE_OFF[1]
        sz = p.z_val - self.agl - DRONE_OFF[2]
        d = self.drone.simGetVehiclePose("Drone1").position
        dist = math.dist((sx, sy, sz), (d.x_val, d.y_val, d.z_val))
        self.drone.moveToPositionAsync(sx, sy, sz, max(0.3, min(2.0, dist / 2.0)),
                                       drivetrain=airsim.DrivetrainType.MaxDegreeOfFreedom,
                                       yaw_mode=airsim.YawMode(False, math.degrees(yaw)),
                                       vehicle_name="Drone1")
        self.last_glide = time.time()

    def rescue(self, n, e, heading, z=None):
        """Simulation only: lift a stuck Husky back to a known-clear pose.
        ``z`` (NED) should come from the destination's measured ground height: the
        survey areas differ by up to ~1.9 m, so 'current z - 0.8' could place the
        Husky below the ground of a higher area."""
        p, _ = self.husky()
        self.car.enableApiControl(True, "Husky1"); self.stop()
        q = airsim.Quaternionr(0, 0, math.sin(heading / 2), math.cos(heading / 2))
        zz = z if z is not None else p.z_val - 0.8
        self.car.simSetVehiclePose(airsim.Pose(airsim.Vector3r(n, e, zz), q),
                                   True, vehicle_name="Husky1")
        time.sleep(4.0); self.car.enableApiControl(False, "Husky1")
        self.glide(force=True); time.sleep(4.0)

    def ensure_airborne(self, log, min_agl=5.0):
        """Get the drone off the ground. takeoffAsync is a no-op on this map and a
        move command from the ground does not always lift it (2026-09-24: drone left
        at -0.07 m AGL after recovery, so every placement failed). Try arm + takeoff
        + climb up to three times; as a last resort place it at altitude, armed, and
        hold a hover there."""
        hp, _ = self.husky()
        def agl():
            return hp.z_val - (self.drone.simGetVehiclePose("Drone1").position.z_val + DRONE_OFF[2])
        if agl() >= min_agl:
            return True
        # 2026-10-01: on RA01 the attempts below leave the landed drone on the ground: after a teleport it free-falls
        # with idle motors. What works (tt_probe.lift, 2026-09-26): command the climb first (not waited on), then
        # teleport to altitude, then hover at once. Claim API control only if needed: re-enabling it on a drone that
        # is already flying resets SimpleFlight and drops it.
        if not self.drone.isApiControlEnabled("Drone1"):
            self.drone.enableApiControl(True, "Drone1")
        if self.drone.getMultirotorState("Drone1").landed_state == airsim.LandedState.Landed:
            self.drone.armDisarm(True, "Drone1")
        tz = hp.z_val - self.agl - DRONE_OFF[2]
        self.drone.moveToZAsync(tz, 3.0, vehicle_name="Drone1"); time.sleep(0.3)
        d = self.drone.simGetVehiclePose("Drone1").position
        self.drone.simSetVehiclePose(airsim.Pose(airsim.Vector3r(d.x_val, d.y_val, tz), airsim.Quaternionr(0, 0, 0, 1)),
                                     True, vehicle_name="Drone1")
        self.drone.hoverAsync(vehicle_name="Drone1"); time.sleep(3.0)
        if agl() >= min_agl:
            log(f"    drone airborne ({agl():.1f} m AGL): climb command, then teleport, then hover")
            return True
        for k in range(3):
            self.drone.enableApiControl(True, "Drone1"); self.drone.armDisarm(True, "Drone1")
            try:
                self.drone.takeoffAsync(timeout_sec=10, vehicle_name="Drone1").join()
            except Exception:
                pass
            d = self.drone.simGetVehiclePose("Drone1").position
            self.drone.moveToPositionAsync(d.x_val, d.y_val, hp.z_val - self.agl - DRONE_OFF[2], 2.0,
                                           vehicle_name="Drone1").join()
            time.sleep(2.0)
            if agl() >= min_agl:
                log(f"    drone airborne ({agl():.1f} m AGL) after {k + 1} attempt(s)")
                return True
        d = self.drone.simGetVehiclePose("Drone1").position
        self.drone.simSetVehiclePose(airsim.Pose(airsim.Vector3r(
            d.x_val, d.y_val, hp.z_val - self.agl - DRONE_OFF[2]), airsim.Quaternionr(0, 0, 0, 1)),
            True, vehicle_name="Drone1")
        self.drone.enableApiControl(True, "Drone1"); self.drone.armDisarm(True, "Drone1")
        self.drone.hoverAsync(vehicle_name="Drone1"); time.sleep(5.0)
        ok = agl() >= min_agl
        log(f"    drone {'airborne' if ok else 'STILL NOT airborne'} after placing it at altitude "
            f"({agl():.1f} m AGL)")
        return ok

    def ground_under_drone(self):
        r = self.drone.simGetImages([airsim.ImageRequest("3", airsim.ImageType.DepthPlanar,
                                                         True, False)], vehicle_name="Drone1")[0]
        if not r.image_data_float or r.width == 0:
            return None
        d = np.asarray(r.image_data_float, dtype=np.float64).reshape(r.height, r.width)
        c = d[r.height // 2 - 10: r.height // 2 + 10, r.width // 2 - 10: r.width // 2 + 10]
        c = c[np.isfinite(c) & (c > 0) & (c < 200)]
        return float(np.median(c)) if c.size > 50 else None

    def place(self, n, e, heading, log, z=None, drone_tol_m=1.5, wait_s=60.0):
        """Simulation only: put the Husky at a start pose without driving.

        2026-09-24: teleporting straight to NO1 (far edge of a survey) dropped the
        Husky before Cesium had streamed collision there; it fell through the world,
        kinematics corrupted and the simulator crashed. So: fly the drone over the
        destination first and wait until its depth camera sees stable ground (tiles
        stream for its view), place the Husky under 5% time dilation, then verify it
        rests at the area's ground height. Returns an error string, or None."""
        if not self.ensure_airborne(log):
            return "drone could not be got airborne"
        sx, sy = n + self.lead * math.cos(heading) - DRONE_OFF[0], e + self.lead * math.sin(heading) - DRONE_OFF[1]
        ref_z = z + 1.0 if z is not None else self.husky()[0].z_val
        sz = ref_z - self.agl - DRONE_OFF[2]
        def go(yaw_deg):
            self.drone.moveToPositionAsync(sx, sy, sz, 4.0,
                                           drivetrain=airsim.DrivetrainType.MaxDegreeOfFreedom,
                                           yaw_mode=airsim.YawMode(False, yaw_deg), vehicle_name="Drone1")
        go(math.degrees(heading))
        # 2026-10-02: a start 140 m away (second test location) failed: after 6 s the slow velocity closing (<= 1.5 m/s)
        # took over and 60 s ran out. Far away: keep re-sending the move; allow ~4 m/s travel time on top of wait_s.
        d0 = self.drone.simGetVehiclePose("Drone1").position
        wait_s += math.hypot(sx - d0.x_val, sy - d0.y_val) / 3.0
        t0 = time.time(); stable, last = 0, None; t_cmd, n_cmd = t0, 1; t_go = t0
        while time.time() - t0 < wait_s:
            d = self.drone.simGetVehiclePose("Drone1").position
            # 2026-10-01: the drone often settles 2-5 m short of the station and stays there (moveToPositionAsync
            # ignores short moves); re-sending the move helped once and failed the next time (2.1 m, 8 tries). Close
            # the last metres with velocity commands instead (as drive_straight_capture.py does for station keeping):
            # after the first 6 s, a 1 s velocity command every loop pass (~1 s) while > 0.75 m from the station.
            err = math.hypot(sx - d.x_val, sy - d.y_val)
            if err > 10.0:
                if time.time() - t_go > 15.0:
                    go(math.degrees(heading)); t_go = time.time()
            elif err >= drone_tol_m * 0.5 and time.time() - t_cmd > 6.0:
                v = max(0.4, min(1.5, 0.6 * err))
                self.drone.moveByVelocityZAsync(v * (sx - d.x_val) / err, v * (sy - d.y_val) / err, sz, 1.0,
                                                drivetrain=airsim.DrivetrainType.MaxDegreeOfFreedom,
                                                yaw_mode=airsim.YawMode(False, math.degrees(heading)),
                                                vehicle_name="Drone1")
                if not n_cmd % 5:
                    log(f"    drone {err:.1f} m from its station: closing with velocity commands")
                n_cmd += 1
            near = math.hypot(sx - d.x_val, sy - d.y_val) < drone_tol_m and abs(sz - d.z_val) < 1.5
            g = self.ground_under_drone() if near else None
            if g is not None and last is not None and abs(g - last) < 0.1:
                stable += 1
            elif g is not None:
                stable = 1
            last = g
            if stable >= 3:
                break
            time.sleep(1.0)
        else:
            return "no stable ground under the drone at the destination"
        if last < self.agl - 3.0:
            # NO1 (2026-09-24): 2.0 m under the drone where 10 m was expected -- a
            # structure or terrain far off the survey estimate; placing there
            # corrupted the Husky's kinematics twice and hung the simulator once.
            return (f"only {last:.1f} m between drone and ground/object at the destination "
                    f"(expected ~{self.agl:.0f} m)")
        # Place 1 m above the ground MEASURED under the drone here, not a per-area
        # estimate: SW2's run-up start lay in the yard, 1.6 m above the SW survey's
        # ground, so the area value put the Husky under the surface (2026-09-24).
        d = self.drone.simGetVehiclePose("Drone1").position
        ground_z = d.z_val + DRONE_OFF[2] + 0.1 + last      # NED, +down; camera 0.1 m below
        self.car.simRunConsoleCommand("slomo 0.05")
        try:
            self.rescue(n, e, heading, ground_z - 1.0)
        finally:
            self.car.simRunConsoleCommand("slomo 1")
        time.sleep(3.0)
        rows = []
        for _ in range(4):
            p, yaw = self.husky()
            rows.append((p.z_val, self.car.getCarState("Husky1").speed)); time.sleep(0.7)
        p, yaw = self.husky()
        resting = abs(rows[-1][0] - rows[-2][0]) < 0.02 and abs(rows[-1][1]) < 0.05
        at_ground = abs(p.z_val - ground_z) < 1.5
        log(f"    placed ({p.x_val:.2f},{p.y_val:.2f},{p.z_val:.2f}) heading "
            f"{math.degrees(yaw):.1f} deg; ground under drone {last:.1f} m; "
            f"{'resting' if resting else 'NOT resting'}"
            f"{'' if at_ground else ' -- NOT at the area ground height'}")
        if not (resting and at_ground):
            return "Husky not resting at the area ground height after placement"
        time.sleep(2.0)
        return None

    def stop(self):
        c = airsim.CarControls(); c.throttle = 0.0; c.brake = 1.0
        self.car.setCarControls(c, "Husky1"); time.sleep(0.8)
        c.brake = 0.0; self.car.setCarControls(c, "Husky1")

    def drive_to(self, waypoints, final_heading, log):
        self.car.enableApiControl(True, "Husky1")
        ctl = airsim.CarControls()
        for wn, we in waypoints[1:]:
            t0 = time.time(); ref = (time.time(), None)
            p, _ = self.husky()
            limit = 25 + 3 * math.dist((p.x_val, p.y_val), (wn, we)) / 0.5
            while True:
                p, yaw = self.husky(); spd = self.car.getCarState("Husky1").speed
                dist = math.dist((p.x_val, p.y_val), (wn, we))
                if dist < 0.6:
                    break
                if time.time() - t0 > limit:
                    self.stop(); return f"timeout on leg to ({wn:.1f},{we:.1f})"
                if ref[1] is None or time.time() - ref[0] > 4.0:
                    # a zero-throttle pivot turns without translating: count it as progress
                    if ref[1] is not None and math.dist(ref[1][:2], (p.x_val, p.y_val)) < 0.15 \
                            and abs(math.atan2(math.sin(yaw - ref[1][2]), math.cos(yaw - ref[1][2]))) \
                            < math.radians(5) and time.time() - t0 > 6:
                        self.stop(); return f"stuck near ({p.x_val:.1f},{p.y_val:.1f})"
                    ref = (time.time(), (p.x_val, p.y_val, yaw))
                err = math.atan2(math.sin(math.atan2(we - p.y_val, wn - p.x_val) - yaw),
                                 math.cos(math.atan2(we - p.y_val, wn - p.x_val) - yaw))
                if abs(err) > math.radians(25):
                    # zero throttle pivots on the spot (~7 deg/s); with throttle the
                    # Husky arcs on a ~6 m radius and circles near waypoints
                    ctl.throttle, ctl.steering = 0.0, math.copysign(1.0, err)
                else:
                    ctl.throttle = max(0.0, min(0.8, 0.35 + 0.55 * (0.7 - spd)))
                    ctl.steering = max(-1.0, min(1.0, 0.9 * err))
                ctl.brake = 0.0
                self.car.setCarControls(ctl, "Husky1"); self.glide()
                time.sleep(0.05)
        # Line up on the route heading: brake to a full stop, then pivot from
        # standstill (zero throttle, ~7 deg/s). Pivoting while still rolling left
        # transfers 54-62 deg off heading on 2026-09-24 and R09 then curved 5 m off
        # its checked line. Verify, retry once, else report failure -> rescue.
        err = None
        for _ in range(2):
            self.stop(); time.sleep(0.5)
            t0 = time.time()
            while time.time() - t0 < 60:
                _, yaw = self.husky()
                err = math.atan2(math.sin(final_heading - yaw), math.cos(final_heading - yaw))
                if abs(err) < math.radians(4):
                    break
                ctl.throttle, ctl.steering, ctl.brake = 0.0, math.copysign(1.0, err), 0.0
                self.car.setCarControls(ctl, "Husky1"); self.glide(); time.sleep(0.05)
            if abs(err) < math.radians(4):
                break
        self.stop()
        if abs(err) >= math.radians(4):
            self.car.enableApiControl(False, "Husky1")
            return f"could not line up: {math.degrees(err):+.1f} deg off route heading"
        self.car.enableApiControl(False, "Husky1")
        self.glide(force=True); time.sleep(4.0)      # drone onto station before capture
        p, yaw = self.husky()
        log(f"    arrived ({p.x_val:.2f},{p.y_val:.2f}) heading {math.degrees(yaw):.1f} deg")
        return None


def check_run(run_dir, stdout):
    need = [run_dir / "metadata.json", run_dir / "Husky1" / "pose_world_frame.txt",
            run_dir / "Husky1" / "imu.txt", run_dir / "Drone1" / "pose_world_frame.txt"]
    missing = [str(f.relative_to(run_dir)) for f in need if not f.exists() or f.stat().st_size == 0]
    if missing:
        return {"gate_failures": [f"missing/empty: {', '.join(missing)}"], "stuck": None,
                "travel_m": None, "frames": None, "in_frame": 0.0, "tilt_p95": None,
                "imu_hz": None}
    m = json.loads((run_dir / "metadata.json").read_text())
    res = {"stuck": m.get("stuck")}
    printed = [float(x) for x in re.findall(r"spd=\s*([0-9.]+)", stdout)]
    # floor scaled to the target: a fixed 0.5 dropped the lower half at a 0.5 m/s target (t04, 2026-10-01)
    rep_med = gate_reported_speed(printed, m.get("target_speed_m_s"))
    h = np.loadtxt(run_dir / "Husky1" / "pose_world_frame.txt", ndmin=2)
    # steps under 1 mm are not motion: on UE 5.4 a parked Husky still shifts by
    # ~1e-6 m, which kept post-drive rows and diluted ground speed (0.25 vs 0.94 m/s)
    keep = np.r_[True, np.hypot(*np.diff(h[:, 1:3], axis=0).T) > 1e-3]
    u = h[keep]; xy = u[:, 1:3]; t = u[:, 0]
    mv = np.where(np.hypot(*(xy - xy[0]).T) > 0.05)[0]
    if len(mv) and rep_med is not None:
        s = t >= t[mv[0]] + 2.0
        if s.sum() > 3:
            # straight drives: chord (unchanged); path drives (--waypoints) curve, so the chord under-reads the
            # ground speed (42 m path, 33.5 m chord -> 0.79x); use the distance along the driven track instead
            if m.get("drive_mode") == "waypoints_pure_pursuit_no_lidar":
                dist = float(np.hypot(*np.diff(xy[s], axis=0).T).sum())
            else:
                dist = math.dist(xy[s][0], xy[s][-1])
            gs = dist / (t[s][-1] - t[s][0])
            res["ground_speed"] = round(gs, 3); res["reported_speed"] = round(rep_med, 3)
    d = np.loadtxt(run_dir / "Drone1" / "pose_world_frame.txt", ndmin=2)
    tilt = np.degrees(np.arccos(np.clip(1 - 2 * (d[:, 5] ** 2 + d[:, 6] ** 2), -1, 1)))
    res["tilt_p95"] = round(float(np.percentile(tilt, 95)), 2)
    # drone height over the Husky's ground at each frame: two 2026-09-24 runs started
    # with the drone on the ground, and "in frame" (horizontal gap only) missed it
    hz = np.interp(d[:, 0], h[:, 0], h[:, 3])
    agl = hz - (d[:, 3] + DRONE_OFF[2])
    h_cmd = float(m.get("hover_agl_m", 10.0))     # band = commanded height ±30 % (7-13 m at 10 m)
    res["drone_agl_in_band"] = round(float(np.mean((agl >= 0.7 * h_cmd) & (agl <= 1.3 * h_cmd))), 3)
    res["in_frame"] = round(m["frames_with_husky_in_footprint"] / max(1, m["frames"]), 3)
    imu = np.loadtxt(run_dir / "Husky1" / "imu.txt", ndmin=2); dt = np.diff(imu[:, 0]); med = np.median(dt)
    res["imu_hz"] = round(1 / med, 1)
    upd = np.r_[True, np.any(np.diff(imu[:, 1:], axis=0) != 0, axis=1)]
    res["imu_updates_per_s"] = round(float(upd.sum() / (imu[-1, 0] - imu[0, 0])), 1)
    res["frames"] = m["frames"]; res["imu_rows"] = m["imu_rows"]
    res["travel_m"] = round(float(math.dist(h[0, 1:3], h[-1, 1:3])), 2)
    fails = []
    if res["stuck"]: fails.append(f"stuck: {res['stuck']}")
    if res["in_frame"] < GATES["in_frame_min"]: fails.append(f"in-frame {res['in_frame']:.0%}")
    if res["tilt_p95"] > GATES["tilt_p95_max"]: fails.append(f"tilt p95 {res['tilt_p95']}")
    if res["drone_agl_in_band"] < 0.9: fails.append(f"drone within ±30% of {h_cmd:g} m AGL in only {res['drone_agl_in_band']:.0%} of frames")
    if "ground_speed" not in res:
        fails.append("no ground speed")
    elif abs(res["ground_speed"] / res["reported_speed"] - 1) > GATES["speed_ratio_tol"]:
        fails.append(f"speed {res['ground_speed']} vs {res['reported_speed']}")
    if res["imu_updates_per_s"] < GATES["imu_updates_per_s_min"]:
        fails.append(f"imu genuine updates {res['imu_updates_per_s']}/s")
    res["gate_failures"] = fails
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--grid", type=Path, required=True)
    ap.add_argument("--routes", type=Path, required=True)
    ap.add_argument("--order", nargs="+", required=True,
                    help="route names; suffix ':rev' to drive a route end -> start")
    ap.add_argument("--speed", type=float, default=0.9)
    ap.add_argument("--placement", choices=["drive", "teleport"], default="drive",
                    help="teleport = place the Husky at each start (simulation only); no "
                         "driven transfers, so no pivoting/circling between runs")
    ap.add_argument("--run-up-m", type=float, default=0.0,
                    help="start this far before the planned line, same heading, so the "
                         "Husky is at speed when the planned section begins")
    ap.add_argument("--throttle-ki", type=float, default=0.0)
    ap.add_argument("--image-hz", type=float, default=2.0,
                    help="nadir image rate. Each 1280x1280 render stalls the game ~0.16 s, "
                         "cutting the CPHusky's genuine IMU updates; 1.0 is enough for "
                         "lead-time frame selection (2-12 s window)")
    ap.add_argument("--agl", type=float, default=10.0)
    ap.add_argument("--lead", type=float, default=4.0)
    ap.add_argument("--session", default=None)
    a = ap.parse_args()

    session = a.session or datetime.now().strftime("%Y%m%d_%H%M%S") + "_routes"
    sdir = REPO / "experiments" / f"{session}_session"
    guard_outputs([sdir])
    sdir.mkdir(parents=True, exist_ok=True)
    shutil.copy(a.grid, sdir / "plan_grid.npz"); shutil.copy(a.routes, sdir / "routes.json")
    logf = (sdir / "session.log").open("a")

    def log(msg):
        print(msg, flush=True); logf.write(msg + "\n"); logf.flush()

    routes = {r["name"]: r for r in json.loads(a.routes.read_text())}
    planner = Planner(a.grid)
    rig = Rig(a.agl, a.lead)
    commit = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "HEAD"],
                            capture_output=True, text=True).stdout.strip()
    record = {"session": session, "started": datetime.now().isoformat(timespec="seconds"),
              "git_commit": commit, "map": "/Game/CityMapCalibrated, Cesium3DTileset_0 only",
              "launch": "standalone -game via scripts/start_cesium_sim.py (slomo landing)",
              "clock": "ScalableClock 1.0", "gates": GATES, "berm_no_go": BERM,
              "image_hz": a.image_hz, "placement": a.placement, "run_up_m": a.run_up_m,
              "throttle_ki": a.throttle_ki, "runs": []}

    for idx, item in enumerate(a.order):
        name, rev = (item.split(":")[0], item.endswith(":rev"))
        r = routes[name]
        s, e = (r["end"], r["start"]) if rev else (r["start"], r["end"])
        L = math.dist(s, e); hdg = math.atan2(e[1] - s[1], e[0] - s[0])
        if a.run_up_m > 0:
            ru = (s[0] - a.run_up_m * math.cos(hdg), s[1] - a.run_up_m * math.sin(hdg))
            if planner.free_line(ru, tuple(s)):
                s = [ru[0], ru[1]]; L = math.dist(s, e)
            else:
                log(f"    run-up for {item} blocked on the map -- starting at the planned start")
        for attempt in (1, 2):
            p, _ = rig.husky()
            log(f"\n=== {idx + 1}/{len(a.order)} {item} attempt {attempt}: "
                f"({s[0]:.1f},{s[1]:.1f}) -> ({e[0]:.1f},{e[1]:.1f}), {L:.1f} m, "
                f"heading {math.degrees(hdg):.0f} deg; Husky at ({p.x_val:.1f},{p.y_val:.1f})")
            rec = {"route": item, "attempt": attempt, "start": s, "end": e,
                   "length_m": round(L, 2), "heading_deg": round(math.degrees(hdg), 1),
                   "placement": a.placement, "run_up_m": a.run_up_m}
            if a.placement == "teleport":
                gz = r.get("ground_z")
                why = rig.place(s[0], s[1], hdg, log, z=(gz - 1.0) if gz is not None else None)
                if why:
                    rec["result"] = f"placement failed: {why}"; record["runs"].append(rec)
                    log(f"    PLACEMENT FAILED: {why}")
                    (sdir / "session.json").write_text(json.dumps(record, indent=2))
                    break
                path = [(s[0], s[1])]
            else:
                path = planner.plan((p.x_val, p.y_val), tuple(s))
            if path is None:
                rec["result"] = "no transfer path"; record["runs"].append(rec)
                log("    NO TRANSFER PATH -- skipping route"); break
            why = None
            if a.placement == "drive":
                log(f"    transfer via {len(path) - 2} waypoint(s): "
                    + " -> ".join(f"({x:.1f},{y:.1f})" for x, y in path))
                why = rig.drive_to(path, hdg, log)
            if why:
                rec["result"] = f"transfer failed: {why}"; record["runs"].append(rec)
                log(f"    TRANSFER FAILED: {why} -- lifting Husky to route start")
                rig.rescue(s[0], s[1], hdg); continue
            tag = f"{session}_{idx + 1:02d}_{name}{'_rev' if rev else ''}_a{attempt}"
            cmd = [PY, "-u", str(REPO / "scripts" / "drive_straight_capture.py"),
                   "--duration", f"{L / a.speed + 15:.0f}", "--max-distance", f"{L:.2f}",
                   "--target-speed", str(a.speed), "--heading-deg", f"{math.degrees(hdg):.2f}",
                   "--image-hz", str(a.image_hz), "--hover-agl", str(a.agl), "--lead", str(a.lead),
                   "--drone-update-s", "2.0", "--drone-vmax", "2.0",
                   "--throttle-ki", str(a.throttle_ki), "--tag", tag]
            pr = subprocess.run(cmd, cwd=str(REPO), capture_output=True, text=True,
                                timeout=L / a.speed + 240)
            out = next((ln.split("-> ")[-1].strip() for ln in pr.stdout.splitlines()
                        if ln.startswith("DONE")), None)
            rec.update(exit=pr.returncode, capture=out)
            if pr.returncode != 0 or out is None:
                rec["result"] = "capture failed"; rec["stderr_tail"] = pr.stderr[-600:]
                record["runs"].append(rec); log(f"    CAPTURE FAILED (exit {pr.returncode})")
                continue
            chk = check_run(Path(out), pr.stdout); rec.update(chk)
            rec["result"] = "pass" if not chk["gate_failures"] else "fail"
            record["runs"].append(rec)
            log(f"    travel {chk['travel_m']} m, frames {chk['frames']}, in-frame "
                f"{chk['in_frame'] or 0:.0%}, tilt p95 {chk['tilt_p95']}, ground/reported speed "
                f"{chk.get('ground_speed')}/{chk.get('reported_speed')}, IMU {chk.get('imu_updates_per_s')} real updates/s "
                f"-> {rec['result'].upper()} {chk['gate_failures'] or ''}")
            (sdir / "session.json").write_text(json.dumps(record, indent=2))
            if rec["result"] == "pass":
                break
            if chk.get("stuck"):
                log("    stuck during capture -- lifting Husky back to route start")
                rig.rescue(s[0], s[1], hdg)
            if idx == 0:
                log("    FIRST RUN FAILED A GATE -- stopping (systematic until shown otherwise)")
                (sdir / "session.json").write_text(json.dumps(record, indent=2)); return
    record["finished"] = datetime.now().isoformat(timespec="seconds")
    passed = [r for r in record["runs"] if r.get("result") == "pass"]
    record["passed_runs"] = len(passed)
    (sdir / "session.json").write_text(json.dumps(record, indent=2))
    log(f"\n=== session done: {len(passed)} passing runs; record {sdir / 'session.json'}")


if __name__ == "__main__":
    main()

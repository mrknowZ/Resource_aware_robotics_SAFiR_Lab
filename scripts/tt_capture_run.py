#!/usr/bin/env python3
"""SIMULATION ONLY: one positive-control capture run across the test-track strips (workstream S, 2026-09-26).

Steps
  1. place the Husky at the lane start with the run heading (run_route_session.Rig.place: drone over the spot,
     depth-measured ground, drop from 1 m under slomo 0.05, check it rests);
  2. check the heading (``rae husky turn`` if it is > 2 deg off);
  3. ``tools/rae capture --heading H --distance L --agl 20 --tag tt_runNN -- --throttle-ki 0.3`` (fixed settings of
     docs/plans/POSITIVE_CONTROL_PROGRAM_2026-09-26.md: 20 m AGL, 4 m lead, auto-station, 0.9 m/s);
  4. from the logged Husky path: which strips of results/20260926_test_track/layout.json it crossed, the
     along-track interval inside each strip, and ``rae check --segments`` on those intervals shrunk by 1 m at each
     end (labels are then pure; Mz = ln(1 + 1-15 Hz band power), label-default Welch);
  5. writes route.json into the capture folder (start, heading, length, lane, strips crossed, layout version).

Usage (herculesvenv python):
    tt_capture_run.py --run 1 --lane-e 8 --direction north
    tt_capture_run.py --run 1 --waypoints <drive_plan.json> --path-name planned --tag-prefix cm_planned \
        --layout-dir results/20260926_test_track_heldout
  With --waypoints the Husky is placed on the first waypoint facing along the path and follows it
  (drive_straight_capture.py --waypoints, pure pursuit); the drive ends at the last waypoint.
Frames: session AirSim NED (= Husky frame). Never commands a physical robot.
"""
import argparse
import json
import math
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
import run_route_session as rrs  # noqa: E402

LAYOUT_DIR_DEFAULT = REPO / "results/20260926_test_track"
LANE_MARGIN_M = 1.5    # lane ends = strip extent +- 1.5 m (Region A tracks: N 15-43 -> 13.5 / 44.5, as before)


def lane_ends(layout, direction):
    """(start, end) of a straight lane along the layout's strips: northings for north/south, eastings for east/west.
    2026-10-02: was fixed at N 13.5 / 44.5 (Region A); derived from the strips so a track at another place works."""
    k = 0 if direction in ("north", "south") else 1
    vals = [pt[k] for st in layout["strips"] for pt in st["polygon_ne_m"]]
    lo, hi = min(vals) - LANE_MARGIN_M, max(vals) + LANE_MARGIN_M
    return (lo, hi) if direction in ("north", "east") else (hi, lo)


def inside(n, e, poly):
    ins = False
    for a in range(len(poly)):
        (n1, e1), (n2, e2) = poly[a], poly[(a + 1) % len(poly)]
        if (e1 > e) != (e2 > e) and n < n1 + (e - e1) * (n2 - n1) / (e2 - e1):
            ins = not ins
    return ins


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", type=int, required=True)
    ap.add_argument("--lane-e", type=float, default=None, help="straight lanes: lane easting (m)")
    ap.add_argument("--lane-n", type=float, default=None, help="east/west lanes: lane northing (m)")
    ap.add_argument("--direction", choices=["north", "south", "east", "west"], default=None,
                    help="straight lanes: direction (north/south need --lane-e, east/west need --lane-n)")
    ap.add_argument("--waypoints", type=Path, default=None, help="drive_plan.json from plan_drive_paths.py")
    ap.add_argument("--path-name", default=None, help="path inside --waypoints (straight, planned)")
    ap.add_argument("--steer-kp", type=float, default=None, help="passed to drive_straight_capture.py (default 0.9)")
    ap.add_argument("--lookahead", type=float, default=None, help="pure-pursuit lookahead, path mode (default 2.0 m)")
    ap.add_argument("--front-hz", type=float, default=0.0, help="log the Husky front camera too (BEV branch)")
    ap.add_argument("--brake-kp", type=float, default=None, help="passed to drive_straight_capture.py (default 0 = never brake)")
    ap.add_argument("--stuck-s", type=float, default=None, help="passed to drive_straight_capture.py (default 3 s)")
    ap.add_argument("--min-throttle", type=float, default=None,
                    help="passed to drive_straight_capture.py (throttle floor; e.g. 0.02 with the brake off)")
    ap.add_argument("--api-brake", action="store_true", help="passed to drive_straight_capture.py (api-brake plugin)")
    ap.add_argument("--smooth-brake", action="store_true", help="passed to drive_straight_capture.py (chatter-free)")
    ap.add_argument("--lidar-hz", type=float, default=0.0, help="log the Husky LiDAR too (lidar_logger.py)")
    ap.add_argument("--speed", type=float, default=0.9, help="target speed, m/s (rae capture --speed; also sets its time limit)")
    ap.add_argument("--fixed-throttle", type=float, default=None,
                    help="drive at this constant throttle instead of speed control (drive_straight_capture.py)")
    ap.add_argument("--agl", type=float, default=20.0)
    ap.add_argument("--gimbal", action="store_true",
                    help="passed to drive_straight_capture.py: software gimbal, the drone camera points straight down "
                         "whatever the drone's tilt (E5, 2026-10-03)")
    ap.add_argument("--log-wheel-energy", action="store_true",
                    help="passed to drive_straight_capture.py: log the plugin's wheel-energy counters per control tick to "
                         "Husky1/wheel_energy.txt (power model route C1; needs the wheel-energy-counters plugin build)")
    ap.add_argument("--tag-prefix", default="tt_run")
    ap.add_argument("--no-place", action="store_true", help="the Husky is already at the start")
    ap.add_argument("--layout-dir", type=Path, default=LAYOUT_DIR_DEFAULT,
                    help="folder with layout.json / layout_objects.json (default: results/20260926_test_track, "
                         "the seed-0 track; e.g. results/20260926_test_track_heldout for the H6 held-out track)")
    a = ap.parse_args()
    layout_dir = a.layout_dir if a.layout_dir.is_absolute() else REPO / a.layout_dir
    LAYOUT = layout_dir / "layout.json"
    LAYOUT_OBJ = layout_dir / "layout_objects.json"
    layout = json.loads(LAYOUT.read_text())
    lo = json.loads(LAYOUT_OBJ.read_text()) if LAYOUT_OBJ.exists() else {}
    extra = []
    if a.waypoints:
        from path_follow import PathFollower
        wp_file = a.waypoints.resolve()
        pts = json.loads(wp_file.read_text())["paths"][a.path_name]["waypoints_ned"]
        fol = PathFollower(pts)
        heading = round(math.degrees(fol.initial_heading()), 2)
        (n0, e0), (n1, e1) = pts[0], pts[-1]
        length = fol.length
        a.lane_e, a.direction = e0, f"path:{a.path_name}"
        extra = ["--waypoints", str(wp_file), "--path-name", a.path_name]
        if a.lookahead is not None:
            extra += ["--lookahead", f"{a.lookahead:g}"]
    elif a.direction is None or (a.direction in ("north", "south") and a.lane_e is None) \
            or (a.direction in ("east", "west") and a.lane_n is None):
        ap.error("give --direction with --lane-e (north/south) or --lane-n (east/west), or --waypoints and --path-name")
    else:
        heading = {"north": 0.0, "east": 90.0, "south": 180.0, "west": -90.0}[a.direction]
        c0, c1 = lane_ends(layout, a.direction)
        if a.direction in ("north", "south"):
            n0, n1, e0, e1 = c0, c1, a.lane_e, a.lane_e
        else:
            n0, n1, e0, e1 = a.lane_n, a.lane_n, c0, c1
        length = abs(c1 - c0)
    tag = f"{a.tag_prefix}{a.run:02d}"
    log = lambda m: print(m, flush=True)  # noqa: E731

    if not a.no_place:
        rig = rrs.Rig(a.agl, 4.0)
        if not rig.drone.isApiControlEnabled("Drone1"):
            rig.drone.enableApiControl(True, "Drone1")
        err = rig.place(n0, e0, math.radians(heading), log)
        if err:
            log(f"PLACE FAILED: {err}")
            return 2
        p, yaw = rig.husky()
        off = (math.degrees(yaw) - heading + 180) % 360 - 180
        log(f"Husky at ({p.x_val:.2f},{p.y_val:.2f}) heading {math.degrees(yaw):.1f} (off {off:+.1f})")
        if abs(off) > 2.0:
            subprocess.run([str(REPO / "tools/rae"), "husky", "turn", f"{heading:g}"], cwd=REPO, check=False)
    if a.gimbal:
        extra = extra + ["--gimbal"]
    if a.log_wheel_energy:
        extra = extra + ["--log-wheel-energy"]
    # with --waypoints the drive stops at the path end; --distance then only sets rae's time limit (length/speed + 25 s)
    cmd = [str(REPO / "tools/rae"), "capture", "--heading", f"{heading:g}",
           "--distance", f"{(length + 10 if a.waypoints else length):.1f}",
           "--agl", f"{a.agl:g}", "--speed", f"{a.speed:g}", "--tag", tag, "--", "--throttle-ki", "0.3"] + extra \
          + (["--steer-kp", f"{a.steer_kp:g}"] if a.steer_kp is not None else []) \
          + (["--front-hz", f"{a.front_hz:g}"] if a.front_hz > 0 else []) \
          + (["--brake-kp", f"{a.brake_kp:g}"] if a.brake_kp is not None else []) \
          + (["--stuck-s", f"{a.stuck_s:g}"] if a.stuck_s is not None else []) \
          + (["--min-throttle", f"{a.min_throttle:g}"] if a.min_throttle is not None else []) \
          + (["--api-brake"] if a.api_brake else []) \
          + (["--smooth-brake"] if a.smooth_brake else []) \
          + (["--lidar-hz", f"{a.lidar_hz:g}"] if a.lidar_hz > 0 else []) \
          + (["--fixed-throttle", f"{a.fixed_throttle:g}"] if a.fixed_throttle is not None else [])
    log("running: " + " ".join(cmd))
    out = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)
    sys.stdout.write(out.stdout[-3000:]); sys.stdout.write(out.stderr[-2000:])
    m = re.findall(r"Output folder: (\S+_capture)", out.stdout)
    if not m:
        log(f"CAPTURE FAILED (no capture folder), rc={out.returncode}")
        return 3
    cap = REPO / m[-1]
    pose = np.loadtxt(cap / "Husky1/pose_world_frame.txt")
    step = np.hypot(*np.diff(pose[:, 1:3], axis=0).T); step[step < 1e-3] = 0.0
    s = np.r_[0.0, np.cumsum(step)]
    crossed, segs = [], []
    for st in layout["strips"]:
        ins = np.array([inside(n, e, st["polygon_ne_m"]) for n, e in pose[:, 1:3]])
        if ins.any():
            a0, a1 = float(s[ins].min()), float(s[ins].max())
            crossed.append({"name": st["name"], "surface": st["surface"], "along_track_m": [round(a0, 2), round(a1, 2)]})
            if a1 - a0 > 3.0:
                segs.append(f"{st['surface']}={a0 + 1.0:.1f}:{a1 - 1.0:.1f}")
    route = {"run": tag, "capture_dir": str(cap.relative_to(REPO)), "created": datetime.now().isoformat(timespec="seconds"),
             "frame": layout["frame"], "map": layout["map"], "layout": str(LAYOUT.relative_to(REPO)),
             "layout_version": lo.get("spec", {}).get("name"), "layout_seed": layout["seed"],
             "start_ne_planned": [n0, e0], "end_ne_planned": [n1, e1],
             "heading_deg": heading,
             **({"waypoints_file": str(wp_file.relative_to(REPO)), "path_name": a.path_name,
                 "path_length_m": round(length, 2)} if a.waypoints else {}),
             "length_m": length, "direction": a.direction, "lane_e_m": a.lane_e, "lane_n_m": a.lane_n,
             "start_ne_actual": [round(float(pose[0, 1]), 3), round(float(pose[0, 2]), 3)],
             "end_ne_actual": [round(float(pose[-1, 1]), 3), round(float(pose[-1, 2]), 3)],
             "travel_m": round(float(s[-1]), 2), "strips_crossed": crossed,
             "check_segments": ",".join(segs), "hover_agl_m": a.agl, "speed_m_s": a.speed, "throttle_ki": 0.3, "fixed_throttle": a.fixed_throttle,
             "log_wheel_energy": a.log_wheel_energy,
             "note": "simulation positive control; spawned props (build_test_track.py), not real terrain"}
    (cap / "route.json").write_text(json.dumps(route, indent=1))
    log(f"route.json -> {cap / 'route.json'}; strips crossed: {[c['name'] for c in crossed]}")
    if segs:
        rc = subprocess.run([str(REPO / "tools/rae"), "check", str(cap.relative_to(REPO)), "--segments", ",".join(segs)],
                            cwd=REPO, capture_output=True, text=True)
        sys.stdout.write(rc.stdout[-2500:])
    log(f"CAPTURE_DIR {cap.relative_to(REPO)}")
    return 0 if out.returncode == 0 else 4


if __name__ == "__main__":
    raise SystemExit(main())

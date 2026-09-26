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
N_SOUTH, N_NORTH = 13.5, 44.5          # lane ends (outside every strip; fence: starts >= N_f(E) + 2.5)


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
    ap.add_argument("--lane-e", type=float, required=True)
    ap.add_argument("--direction", choices=["north", "south"], required=True)
    ap.add_argument("--agl", type=float, default=20.0)
    ap.add_argument("--tag-prefix", default="tt_run")
    ap.add_argument("--no-place", action="store_true", help="the Husky is already at the start")
    ap.add_argument("--layout-dir", type=Path, default=LAYOUT_DIR_DEFAULT,
                    help="folder with layout.json / layout_objects.json (default: results/20260926_test_track, "
                         "the seed-0 track; e.g. results/20260926_test_track_heldout for the H6 held-out track)")
    a = ap.parse_args()
    heading = 0.0 if a.direction == "north" else 180.0
    n0, n1 = (N_SOUTH, N_NORTH) if a.direction == "north" else (N_NORTH, N_SOUTH)
    length = abs(n1 - n0)
    tag = f"{a.tag_prefix}{a.run:02d}"
    layout_dir = a.layout_dir if a.layout_dir.is_absolute() else REPO / a.layout_dir
    LAYOUT = layout_dir / "layout.json"
    LAYOUT_OBJ = layout_dir / "layout_objects.json"
    layout = json.loads(LAYOUT.read_text())
    lo = json.loads(LAYOUT_OBJ.read_text()) if LAYOUT_OBJ.exists() else {}
    log = lambda m: print(m, flush=True)  # noqa: E731

    if not a.no_place:
        rig = rrs.Rig(a.agl, 4.0)
        if not rig.drone.isApiControlEnabled("Drone1"):
            rig.drone.enableApiControl(True, "Drone1")
        err = rig.place(n0, a.lane_e, math.radians(heading), log)
        if err:
            log(f"PLACE FAILED: {err}")
            return 2
        p, yaw = rig.husky()
        off = (math.degrees(yaw) - heading + 180) % 360 - 180
        log(f"Husky at ({p.x_val:.2f},{p.y_val:.2f}) heading {math.degrees(yaw):.1f} (off {off:+.1f})")
        if abs(off) > 2.0:
            subprocess.run([str(REPO / "tools/rae"), "husky", "turn", f"{heading:g}"], cwd=REPO, check=False)
    cmd = [str(REPO / "tools/rae"), "capture", "--heading", f"{heading:g}", "--distance", f"{length:g}",
           "--agl", f"{a.agl:g}", "--tag", tag, "--", "--throttle-ki", "0.3"]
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
             "start_ne_planned": [n0, a.lane_e], "end_ne_planned": [n1, a.lane_e], "heading_deg": heading,
             "length_m": length, "direction": a.direction, "lane_e_m": a.lane_e,
             "start_ne_actual": [round(float(pose[0, 1]), 3), round(float(pose[0, 2]), 3)],
             "end_ne_actual": [round(float(pose[-1, 1]), 3), round(float(pose[-1, 2]), 3)],
             "travel_m": round(float(s[-1]), 2), "strips_crossed": crossed,
             "check_segments": ",".join(segs), "hover_agl_m": a.agl, "speed_m_s": 0.9, "throttle_ki": 0.3,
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

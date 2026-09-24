#!/usr/bin/env python3
"""Capture several runs back and forth along one corridor the robot has already
driven clear, checking each run before starting the next.

WHY A CORRIDOR
--------------
drive_straight_capture.py has no obstacle avoidance. The only ground known to be
clear is the stretch a previous run actually drove. Each run starts by heading
toward the corridor midpoint and U-turns every --reverse-at-m, so it stays inside
that stretch.

CAVEAT FOR ANALYSIS
-------------------
Runs over one corridor revisit the same ground. Leave-one-run-out folds are then
not terrain-independent: the held-out run's ground also appears in training.
Treat any score from this session as optimistic, and say so when reporting it.

PER-RUN GATES (session stops on the first failure)
--------------------------------------------------
* driver exit code 0
* Husky inside the nadir footprint in >= 80% of frames
* drone tilt p95 <= 15 deg (the per-tick drone loop produced 35-45 deg orbits
  on this map; glide mode measured p95 7.8 deg)
* IMU rows present
"""
import argparse
import json
import math
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import numpy as np

sys.path.append("/home/holetown/hercules_ws/HERCULES/PythonClient")
import hercules_cosysairsim as airsim

REPO = Path(__file__).resolve().parent.parent
PY = "/home/holetown/hercules_ws/herculesvenv/bin/python"


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--start", type=float, nargs=2, required=True,
                    help="corridor start x y (NED, Husky frame)")
    ap.add_argument("--heading-deg", type=float, required=True,
                    help="corridor heading from start toward the far end")
    ap.add_argument("--length", type=float, required=True, help="known-clear length, m")
    ap.add_argument("--runs", type=int, default=6)
    ap.add_argument("--duration", type=float, default=70.0)
    ap.add_argument("--reverse-at-m", type=float, default=18.0)
    ap.add_argument("--session", default=None)
    a = ap.parse_args()

    session = a.session or datetime.now().strftime("%Y%m%d_%H%M%S") + "_corridor"
    hdg = math.radians(a.heading_deg)
    ux, uy = math.cos(hdg), math.sin(hdg)
    car = airsim.CarClient(port=41452, timeout_value=10); car.confirmConnection()

    runs = []
    for i in range(a.runs):
        p = car.simGetVehiclePose("Husky1").position
        along = (p.x_val - a.start[0]) * ux + (p.y_val - a.start[1]) * uy
        run_hdg = a.heading_deg if along < a.length / 2 else (a.heading_deg + 180) % 360
        tag = f"{session}_r{i:02d}"
        print(f"\n=== run {i + 1}/{a.runs}: at {along:.1f} m along corridor, "
              f"heading {run_hdg:.0f} deg ===", flush=True)
        cmd = [PY, "-u", str(REPO / "scripts" / "drive_straight_capture.py"),
               "--duration", str(a.duration), "--target-speed", "0.9",
               "--heading-deg", str(run_hdg), "--reverse-at-m", str(a.reverse_at_m),
               "--image-hz", "2", "--hover-agl", "10", "--lead", "4",
               "--drone-update-s", "2.0", "--drone-vmax", "2.0", "--tag", tag]
        r = subprocess.run(cmd, cwd=str(REPO), capture_output=True, text=True,
                           timeout=a.duration + 240)
        out = next((ln.split("-> ")[-1].strip() for ln in r.stdout.splitlines()
                    if ln.startswith("DONE")), None)
        rec = {"run": i, "tag": tag, "exit": r.returncode, "heading_deg": run_hdg,
               "dir": out}
        ok = r.returncode == 0 and out is not None
        if ok:
            d = Path(out)
            m = json.loads((d / "metadata.json").read_text())
            pose = np.loadtxt(d / "Drone1" / "pose_world_frame.txt", ndmin=2)
            x, y = pose[:, 5], pose[:, 6]
            tilt = np.degrees(np.arccos(np.clip(1 - 2 * (x ** 2 + y ** 2), -1, 1)))
            seen = m["frames_with_husky_in_footprint"] / max(1, m["frames"])
            rec.update(frames=m["frames"], seen_frac=round(seen, 3),
                       imu_rows=m["imu_rows"], usable_s=m["usable_motion_s"],
                       tilt_median=round(float(np.median(tilt)), 2),
                       tilt_p95=round(float(np.percentile(tilt, 95)), 2))
            print(f"    frames {m['frames']}  in-frame {seen:.0%}  imu {m['imu_rows']}  "
                  f"usable {m['usable_motion_s']} s  tilt median {rec['tilt_median']} "
                  f"p95 {rec['tilt_p95']} deg", flush=True)
            fails = []
            if seen < 0.8: fails.append(f"in-frame {seen:.0%} < 80%")
            if rec["tilt_p95"] > 15: fails.append(f"tilt p95 {rec['tilt_p95']} > 15")
            if m["imu_rows"] == 0: fails.append("no IMU rows")
            if fails:
                ok = False
                rec["gate_failures"] = fails
        else:
            rec["stderr_tail"] = r.stderr.strip()[-500:]
            print(f"    driver failed (exit {r.returncode}): {rec['stderr_tail'][-300:]}",
                  flush=True)
        runs.append(rec)
        if not ok:
            print(f"    STOPPING SESSION: {rec.get('gate_failures', 'driver failure')}",
                  flush=True)
            break

    manifest = REPO / "experiments" / f"{session}_session.json"
    manifest.write_text(json.dumps({
        "session": session, "created": datetime.now().isoformat(timespec="seconds"),
        "map": "/Game/CityMapCalibrated (Cesium, 3 tilesets loaded)",
        "corridor": {"start": a.start, "heading_deg": a.heading_deg, "length_m": a.length},
        "caveat": "all runs revisit one corridor; LORO folds are not terrain-independent",
        "runs": runs}, indent=2))
    good = sum(1 for r in runs if "gate_failures" not in r and r.get("exit") == 0)
    print(f"\n=== {good}/{len(runs)} runs passed the gates; manifest {manifest} ===")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Capture a set of independent traverses across the validation landscape.

WHY A SET
---------
Leave-one-run-out cross-validation is the only protocol this project accepts for
a headline number, after a single held-out run once produced rho = +0.347 where
the pooled figure over all folds was +0.012. LORO needs runs, not just samples,
and they have to be genuinely independent -- two recorders once captured the
same physical drive and the duplicate was only caught because the median
position difference was 0.000 m.

So each run here starts from a different place and heading on the landscape, and
the traverses are laid out to cross the terrain's own structure rather than
repeat one line.

LAYOUT
------
The landscape spans NED x, y in [-25.2, +25.2] m with the robot spawning at the
centre. Runs along +y cross the heightmap's zone bands; runs along +x cross only
the coarse relief. Both are included, because the label tracks relief curvature
(rho = +0.856) rather than surface type, and a dataset of one geometry would not
show whether that generalises.

Each run is driven by scripts/drive_straight_capture.py, which owns the drone
station-keeping, the closed-loop speed control and the simulator-clock stamping.
This script only positions the vehicle and invokes it.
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

REPO = Path(__file__).resolve().parent.parent
DRIVER = REPO / "scripts" / "drive_straight_capture.py"
PY = "/home/holetown/hercules_ws/herculesvenv/bin/python"

# (start_x, start_y, heading_deg, label).  Heading 0 = +x (north), 90 = +y (east).
# Kept >=5 m inside the landscape edge: driving off it produced a physics blowup.
RUNS = [
    (-15.0, -19.0,  90.0, "east_xm15"),
    ( -7.5, -19.0,  90.0, "east_xm07"),
    (  0.0, -19.0,  90.0, "east_x000"),
    (  7.5, -19.0,  90.0, "east_xp07"),
    ( 15.0, -19.0,  90.0, "east_xp15"),
    (-19.0, -11.0,   0.0, "north_ym11"),
    (-19.0,   0.0,   0.0, "north_y000"),
    (-19.0,  11.0,   0.0, "north_yp11"),
]


def place(car, x, y, heading_deg, settle=3.5):
    """Put the Husky at a start pose and let it settle before the run begins.

    simSetVehiclePose does not zero velocity, so physics is paused across the
    move and the vehicle is given time to come to rest afterwards; a run started
    on a moving vehicle spends its first seconds outside the accepted speed band.
    """
    yaw = math.radians(heading_deg)
    q = airsim.Quaternionr(0.0, 0.0, math.sin(yaw / 2), math.cos(yaw / 2))
    car.simPause(True)
    car.simSetVehiclePose(airsim.Pose(airsim.Vector3r(x, y, 0.2), q),
                          True, vehicle_name="Husky1")
    car.simPause(False)
    time.sleep(settle)
    p = car.simGetVehiclePose("Husky1").position
    k = car.getCarState("Husky1").kinematics_estimated.position
    drift = math.dist((p.x_val, p.y_val, p.z_val), (k.x_val, k.y_val, k.z_val))
    return p, drift


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs", type=int, default=len(RUNS),
                    help="how many of the laid-out runs to capture")
    ap.add_argument("--start-at", type=int, default=0)
    ap.add_argument("--duration", type=float, default=45.0)
    ap.add_argument("--target-speed", type=float, default=0.9)
    ap.add_argument("--image-hz", type=float, default=2.0)
    ap.add_argument("--agl", type=float, default=10.0)
    ap.add_argument("--lead", type=float, default=4.0)
    ap.add_argument("--session", default=None)
    a = ap.parse_args()

    session = a.session or datetime.now().strftime("%Y%m%d_%H%M%S") + "_landscape"
    root = REPO / "experiments" / session
    root.mkdir(parents=True, exist_ok=True)

    car = airsim.CarClient(port=41452, timeout_value=10)
    car.confirmConnection()

    done, failed = [], []
    for i in range(a.start_at, min(a.start_at + a.runs, len(RUNS))):
        x, y, hdg, label = RUNS[i]
        print(f"\n=== run {i + 1}/{len(RUNS)}  {label}  "
              f"start ({x:.1f}, {y:.1f}) heading {hdg:.0f} deg ===", flush=True)
        p, drift = place(car, x, y, hdg)
        print(f"    placed at ({p.x_val:.2f}, {p.y_val:.2f}, {p.z_val:.3f})  "
              f"pose/kinematics drift {drift:.6f} m", flush=True)
        if drift > 1.0:
            print(f"    ABORT: kinematics diverged before the run started", flush=True)
            failed.append((label, f"kinematics drift {drift:.2f} m"))
            continue

        tag = f"{session}_{i:02d}_{label}"
        cmd = [PY, str(DRIVER),
               "--duration", str(a.duration),
               "--target-speed", str(a.target_speed),
               "--heading-deg", str(hdg),
               "--image-hz", str(a.image_hz),
               "--hover-agl", str(a.agl),
               "--lead", str(a.lead),
               "--tag", tag]
        t0 = time.time()
        r = subprocess.run(cmd, cwd=str(REPO), capture_output=True, text=True,
                           timeout=a.duration + 180)
        print(f"    driver exit {r.returncode} in {time.time() - t0:.0f}s", flush=True)
        tail = [ln for ln in r.stdout.strip().splitlines() if ln.strip()][-6:]
        for ln in tail:
            print(f"      {ln}", flush=True)
        if r.returncode != 0:
            print(f"      stderr: {r.stderr.strip()[-400:]}", flush=True)
            failed.append((label, f"exit {r.returncode}"))
        else:
            done.append(label)

    print(f"\n=== {len(done)} captured, {len(failed)} failed ===")
    for lbl, why in failed:
        print(f"    FAILED {lbl}: {why}")
    (root / "session.json").write_text(json.dumps({
        "session": session,
        "captured": done,
        "failed": [{"run": l, "reason": w} for l, w in failed],
        "duration_s": a.duration,
        "target_speed_m_s": a.target_speed,
        "agl_m": a.agl,
        "lead_m": a.lead,
        "image_hz": a.image_hz,
        "layout": [{"x": r[0], "y": r[1], "heading_deg": r[2], "label": r[3]}
                   for r in RUNS],
    }, indent=2))
    print(f"session manifest: {root / 'session.json'}")


if __name__ == "__main__":
    main()

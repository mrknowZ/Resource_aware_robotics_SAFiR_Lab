#!/usr/bin/env python3
"""Phase 3 simulator check for the UE 5.4 port: repeat a known 5.2 run and compare.

WHY
---
A clean build proves only that the code compiles. The port could still have
lost the GFrameCounter kinematics guard, changed the physics rate, or broken the
drone glide -- and captures would look healthy while being worthless
(docs/plans/UE54_UPGRADE_PLAN.md, Phase 3).

WHAT
----
1. Gets the drone airborne (Rig.ensure_airborne) and settled over the Husky.
2. Repeats the 5.2 reference drive with drive_straight_capture.py using the
   reference run's own metadata (heading, speed, distance, glide settings).
3. While it drives, polls simGetVehiclePose and getCarState kinematics and
   records their disagreement (the kinematics guard check).
4. Scores the new run and the reference with run_route_session.check_run and
   adds gyro statistics; writes parity.json next to the new capture.

Usage (simulator already running and READY):
    herculesvenv/bin/python scripts/ue54_parity_probe.py \
        --reference experiments/20260924_001735_imu_rate_probe_capture --tag ue54_parity
"""

if __package__:
    from .field.output_safety import guard_outputs
else:
    from field.output_safety import guard_outputs
import argparse
import json
import math
import subprocess
import sys
import threading
import time
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
import run_route_session as rrs  # noqa: E402  (also imports hercules_cosysairsim)


def gyro_stats(run_dir):
    imu = np.loadtxt(run_dir / "Husky1" / "imu.txt", ndmin=2)
    g = imu[:, 4:7]
    return {"gyro_abs_max": [round(float(x), 4) for x in np.abs(g).max(axis=0)],
            "gyro_std": [round(float(x), 5) for x in g.std(axis=0)],
            "gyro_all_zero": bool(np.all(g == 0)),
            "accel_z_std": round(float(imu[:, 3].std()), 4)}


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--reference", type=Path, required=True, help="5.2 capture to repeat")
    ap.add_argument("--tag", default="ue54_parity")
    ap.add_argument("--score-only", type=Path, default=None,
                    help="skip driving; score this existing capture against the reference "
                         "(pose-vs-kinematics polling is then unavailable)")
    a = ap.parse_args()
    a.reference = a.reference.resolve()
    ref = json.loads((a.reference / "metadata.json").read_text())
    if a.score_only:
        write_report(a.reference, a.score_only.resolve(), "", [], None)
        return

    rig = rrs.Rig(ref["hover_agl_m"], ref["lead_m"])
    log = lambda m: print(m, flush=True)
    if not rig.ensure_airborne(log):
        log("drone could not be made airborne -- stopping"); sys.exit(1)
    for _ in range(6):                       # settle over the Husky before capturing
        rig.glide(force=True); time.sleep(2.0)

    cmd = [sys.executable, "-u", str(REPO / "scripts" / "drive_straight_capture.py"),
           "--target-speed", str(ref["target_speed_m_s"]),
           "--heading-deg", str(ref["heading_hold_deg"]),
           "--max-distance", str(ref["max_distance_m"]),
           "--hover-agl", str(ref["hover_agl_m"]), "--lead", str(ref["lead_m"]),
           "--drone-update-s", str(ref["drone_update_s"]),
           "--drone-vmax", str(ref["drone_vmax_m_s"]),
           "--duration", "40", "--tag", a.tag]
    if ref.get("throttle_ki") is not None:
        cmd += ["--throttle-ki", str(ref["throttle_ki"])]
    log("running: " + " ".join(cmd[2:]))

    gaps, stop = [], threading.Event()
    def poll():
        car = rrs.airsim.CarClient(port=41452, timeout_value=15)
        while not stop.is_set():
            p = car.simGetVehiclePose("Husky1").position
            k = car.getCarState("Husky1").kinematics_estimated.position
            gaps.append(math.dist((p.x_val, p.y_val, p.z_val), (k.x_val, k.y_val, k.z_val)))
            time.sleep(0.2)
    th = threading.Thread(target=poll, daemon=True); th.start()
    pr = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)
    stop.set(); th.join(2.0)
    print(pr.stdout[-1500:]); print(pr.stderr[-800:], file=sys.stderr)

    run_dir = None
    for line in pr.stdout.splitlines():
        if "experiments/" in line and "_capture" in line:
            cand = REPO / line[line.index("experiments/"):].split()[0].rstrip(".:,")
            if cand.is_dir():
                run_dir = cand
    if run_dir is None:
        caps = sorted((REPO / "experiments").glob(f"*_{a.tag}_capture"))
        run_dir = caps[-1] if caps else None
    if run_dir is None:
        log("no capture directory found -- stopping"); sys.exit(1)

    guard_outputs([run_dir / "capture_stdout.txt", run_dir / "parity.json"])
    (run_dir / "capture_stdout.txt").write_text(pr.stdout)
    write_report(a.reference, run_dir, pr.stdout, gaps, pr.returncode)


def write_report(reference, run_dir, stdout, gaps, returncode):
    if not stdout and (run_dir / "capture_stdout.txt").exists():
        stdout = (run_dir / "capture_stdout.txt").read_text()
    new = rrs.check_run(run_dir, stdout); new.update(gyro_stats(run_dir))
    prev = run_dir / "parity.json"
    if not gaps and prev.exists():          # re-scoring must not drop a measurement it cannot redo
        new["pose_vs_kinematics_m"] = json.loads(prev.read_text())["ue_5_4"].get("pose_vs_kinematics_m")
    else:
        new["pose_vs_kinematics_m"] = {"median": round(float(np.median(gaps)), 4) if gaps else None,
                                       "max": round(float(np.max(gaps)), 4) if gaps else None,
                                       "n": len(gaps)}
    old = rrs.check_run(reference, ""); old.update(gyro_stats(reference))
    out = {"reference_5_2": str(reference.relative_to(REPO)), "run_5_4": str(run_dir.relative_to(REPO)),
           "capture_exit_code": returncode, "ue_5_2": old, "ue_5_4": new}
    (run_dir / "parity.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()

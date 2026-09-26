#!/usr/bin/env python3
"""SIMULATION ONLY: get the drone airborne and on station above the Husky.

Why this exists: ``takeoffAsync`` does nothing on these maps and a move command
from the ground does not always lift the drone (docs/knowledge_base/capture.md),
and ``survey_topview.py`` does NOT take off by itself -- with the drone on the
ground it "surveys" from 0.2 m. This wraps the proven route-session code:

1. ``run_route_session.Rig.ensure_airborne`` -- arm + takeoff + climb up to three
   times, else place the drone at altitude and hover.
2. ``Rig.glide`` -- one smooth ``moveToPosition`` every 2 s towards the station
   point (``--lead`` m ahead of the Husky along its heading, ``--agl`` m above
   it), until within 1 m horizontally and 1 m in height, or 30 s pass.

Talks only to the simulator's AirSim RPC ports on this machine (127.0.0.1:41451
and 41452). It never commands a physical robot and never moves the Husky.

Usage:
    herculesvenv/bin/python scripts/drone_up.py --agl 10
"""
import argparse
import math
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
import run_route_session as rrs  # noqa: E402  (Rig; also imports hercules_cosysairsim)


def station_error(rig):
    """(height above the Husky, horizontal distance to the station point), metres."""
    h, yaw = rig.husky()
    d = rig.drone.simGetVehiclePose("Drone1").position
    off = rrs.DRONE_OFF
    agl = h.z_val - (d.z_val + off[2])
    sx, sy = h.x_val + rig.lead * math.cos(yaw), h.y_val + rig.lead * math.sin(yaw)
    return agl, math.hypot(d.x_val + off[0] - sx, d.y_val + off[1] - sy)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--agl", type=float, default=10.0,
                    help="height above the Husky in metres (5-60; captures use 10 or 20)")
    ap.add_argument("--lead", type=float, default=4.0,
                    help="station point this far ahead of the Husky along its heading (m)")
    ap.add_argument("--timeout", type=float, default=30.0, help="seconds allowed to reach the station")
    a = ap.parse_args()
    if not 5.0 <= a.agl <= 60.0:
        raise SystemExit("--agl must be between 5 and 60 m")

    rig = rrs.Rig(a.agl, a.lead)
    agl, dist = station_error(rig)
    print(f"drone now {agl:.1f} m above the Husky, {dist:.1f} m from the station point", flush=True)
    if not rig.ensure_airborne(lambda m: print(m, flush=True)):
        print("FAILED: the drone could not be got airborne. Check `rae status`; restarting the "
              "simulation usually clears it.")
        return 1

    # ensure_airborne returns at once when the drone is already high enough, without
    # enabling API control; SimpleFlight silently ignores moveToPosition without it
    # (review 2026-09-25), so claim control here every time.
    rig.drone.enableApiControl(True, "Drone1")
    rig.drone.armDisarm(True, "Drone1")
    t0 = time.time()
    while True:
        rig.glide(force=True)
        time.sleep(2.0)
        agl, dist = station_error(rig)
        print(f"  {time.time() - t0:5.1f} s: {agl:5.1f} m above the Husky, {dist:4.1f} m from station",
              flush=True)
        if abs(agl - a.agl) < 1.0 and dist < 1.0:
            break
        if time.time() - t0 > a.timeout:
            print(f"NOT on station after {a.timeout:.0f} s (height {agl:.1f} m, {dist:.1f} m off). "
                  "It is airborne; run again or check `rae status`.")
            return 2
    k = rig.drone.getMultirotorState("Drone1").kinematics_estimated
    q = k.orientation
    tilt = math.degrees(math.acos(max(-1.0, min(1.0, 1 - 2 * (q.x_val ** 2 + q.y_val ** 2)))))
    print(f"READY: drone {agl:.1f} m above the Husky, {dist:.1f} m from station, tilt {tilt:.1f} deg")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

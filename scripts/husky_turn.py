#!/usr/bin/env python3
"""SIMULATION ONLY: turn the Husky in place to a heading, then check it rests.

Why teleport instead of driving: a pivot while rolling left runs 54-62 deg off
heading, and throttle turns circle on a ~6 m radius (docs/knowledge_base/
capture.md). ``drive_straight_capture.py`` holds the heading it is given, so
the Husky should already face that way before a capture.

How: ``run_route_session.Rig.rescue(x, y, heading, z=current_z - 0.3)`` -- brake,
set the pose at the SAME position with the new heading, 0.3 m higher (NED: a
smaller z is higher) so it cannot be placed into the ground, let it drop and
settle, then move the drone back onto station above it. The drone keeps its
current height (``--agl`` overrides).

Afterwards the Husky is sampled five times, 0.7 s apart; the last two samples
must show it resting (speed < 0.05 m/s, z changing < 2 cm), and it must not have
dropped more than 1 m (which
would mean it fell through the world). If it did, fix it by hand -- see "Robot
falls through the world" in docs/knowledge_base/simulator.md; this script does
not reset anything.

Heading: degrees from north (x) towards east (y), the convention of
``drive_straight_capture.py --heading-deg``; |heading| <= 360.

Talks only to the simulator's AirSim RPC ports on this machine. Never commands a
physical robot.

Usage:
    herculesvenv/bin/python scripts/husky_turn.py -- -48.2
"""
import argparse
import math
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
import run_route_session as rrs  # noqa: E402  (Rig; also imports hercules_cosysairsim)


def wrap_deg(x):
    return (x + 180.0) % 360.0 - 180.0


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("heading_deg", type=float, help="target heading, degrees (north=0, east=90)")
    ap.add_argument("--agl", type=float, default=None,
                    help="drone height above the Husky afterwards (default: keep its current height)")
    a = ap.parse_args()
    if abs(a.heading_deg) > 360.0:
        raise SystemExit("heading must be between -360 and 360 degrees")

    rig = rrs.Rig(10.0, 4.0)
    p0, yaw0 = rig.husky()
    spd0 = rig.car.getCarState("Husky1").speed
    if abs(spd0) > 0.3:
        raise SystemExit(f"the Husky is moving ({spd0:.2f} m/s) -- is a capture running? Not turning.")
    d = rig.drone.simGetVehiclePose("Drone1").position
    cur_agl = p0.z_val - (d.z_val + rrs.DRONE_OFF[2])
    rig.agl = a.agl if a.agl is not None else (cur_agl if cur_agl >= 5.0 else 10.0)
    target = math.radians(a.heading_deg)
    print(f"Husky at ({p0.x_val:.2f}, {p0.y_val:.2f}, z {p0.z_val:.3f}), heading "
          f"{math.degrees(yaw0):.1f} deg -> turning to {wrap_deg(a.heading_deg):.1f} deg "
          f"(drone to {rig.agl:.1f} m above it)", flush=True)

    rig.rescue(p0.x_val, p0.y_val, target, z=p0.z_val - 0.3)

    rows = []
    for _ in range(5):
        p, yaw = rig.husky()
        rows.append((p.z_val, rig.car.getCarState("Husky1").speed, yaw))
        time.sleep(0.7)
    z_end, spd_end, yaw_end = rows[-1]
    resting = abs(rows[-1][0] - rows[-2][0]) < 0.02 and abs(spd_end) < 0.05
    fell = z_end - p0.z_val > 1.0            # NED: larger z is lower
    err = wrap_deg(math.degrees(yaw_end) - a.heading_deg)
    print(f"now heading {math.degrees(yaw_end):.1f} deg (error {err:+.1f} deg), z {z_end:.3f} "
          f"(was {p0.z_val:.3f}), speed {spd_end:.2f} m/s -> {'resting' if resting else 'NOT resting'}")
    if fell:
        print("PROBLEM: the Husky dropped more than 1 m -- it may be falling through the world. "
              "Do not capture. See docs/knowledge_base/simulator.md, 'Robot falls through the world'.")
        return 2
    if not resting:
        print("PROBLEM: the Husky is not resting yet. Check `rae status` in a few seconds before capturing.")
        return 2
    if abs(err) > 3.0:
        print("PROBLEM: heading is more than 3 deg off the target. Run the turn again.")
        return 2
    print("OK: ready to capture on this heading.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

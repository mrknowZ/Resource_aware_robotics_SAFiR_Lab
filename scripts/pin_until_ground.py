#!/usr/bin/env python3
"""Hold a vehicle in place until Cesium collision exists beneath it, then release.

WHY: at Play start no tile collision has streamed, so the vehicle free-falls.
Lowering the spawn height does NOT fix this -- tested 2026-09-19 with
Husky1.Z=54 (just above measured ground): it still fell to z=3148 -> 4118 m
with speeds reaching 5.5e22. There is nothing to land on at ANY height.

WHAT WORKS: re-applying the pose at a few Hz pins the vehicle in place. In
-game mode the view camera follows the vehicle, so pinning it also keeps
Cesium streaming tiles at that exact spot. After the hold, release and let it
settle onto terrain that now exists.

Release is verified, not assumed: settle requires the height to stop changing,
and the result reports roll/pitch so a flipped landing is visible rather than
silently accepted.
"""
import argparse
import math
import sys
import time

sys.path.append("/home/holetown/hercules_ws/HERCULES/PythonClient")
import hercules_cosysairsim as airsim


def rpy(q):
    roll = math.degrees(math.atan2(2 * (q.w_val * q.x_val + q.y_val * q.z_val),
                                   1 - 2 * (q.x_val ** 2 + q.y_val ** 2)))
    pitch = math.degrees(math.asin(max(-1.0, min(1.0, 2 * (q.w_val * q.y_val - q.z_val * q.x_val)))))
    return roll, pitch


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vehicle", default="Husky1")
    ap.add_argument("--port", type=int, default=41452)
    ap.add_argument("--multirotor", action="store_true")
    ap.add_argument("--x", type=float, default=0.0)
    ap.add_argument("--y", type=float, default=0.0)
    ap.add_argument("--hold-z", type=float, default=57.0,
                    help="NED z to pin at; a few m above expected ground")
    ap.add_argument("--hold-s", type=float, default=60.0)
    ap.add_argument("--pin-hz", type=float, default=5.0)
    ap.add_argument("--settle-s", type=float, default=20.0)
    args = ap.parse_args()

    cl = airsim.MultirotorClient(port=args.port) if args.multirotor \
        else airsim.CarClient(port=args.port)
    cl.confirmConnection()

    level = airsim.Quaternionr(0, 0, 0, 1)
    pose = airsim.Pose(airsim.Vector3r(args.x, args.y, args.hold_z), level)

    print(f"pinning {args.vehicle} at ({args.x},{args.y},{args.hold_z}) for {args.hold_s:.0f}s "
          f"so tiles stream there")
    t0 = time.time()
    dt = 1.0 / args.pin_hz
    while time.time() - t0 < args.hold_s:
        cl.simSetVehiclePose(pose, True, vehicle_name=args.vehicle)
        el = time.time() - t0
        if int(el) % 15 == 0 and el % 15 < dt:
            try:
                col = cl.simGetCollisionInfo(vehicle_name=args.vehicle)
                print(f"  t={el:4.0f}s pinned; collided={col.has_collided} obj={col.object_name}")
            except Exception:
                pass
        time.sleep(dt)

    print("releasing; watching for settle")
    prev, stable = None, 0
    for k in range(int(args.settle_s)):
        time.sleep(1.0)
        p = cl.simGetVehiclePose(vehicle_name=args.vehicle)
        z = p.position.z_val
        r, pi = rpy(p.orientation)
        if prev is not None and abs(z - prev) < 0.02:
            stable += 1
        else:
            stable = 0
        prev = z
        print(f"  t={k+1:3d}s z={z:9.2f} roll={r:+7.1f} pitch={pi:+6.1f}")
        if stable >= 3:
            break

    p = cl.simGetVehiclePose(vehicle_name=args.vehicle)
    r, pi = rpy(p.orientation)
    drop = p.position.z_val - args.hold_z
    upright = abs(r) < 20 and abs(pi) < 20
    settled = stable >= 3
    print(f"RESULT settled={settled} drop={drop:+.2f} m final_z={p.position.z_val:.2f} "
          f"roll={r:+.1f} pitch={pi:+.1f} upright={upright}")
    return 0 if (settled and upright) else 1


if __name__ == "__main__":
    sys.exit(main())

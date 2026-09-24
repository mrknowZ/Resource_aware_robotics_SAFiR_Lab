#!/usr/bin/env python3
"""Hold both vehicles in place until Cesium ground has streamed in, then release.

Launching straight into a Cesium level drops the vehicles before any tile has
loaded, so there is no collision under them at any height -- recorded in
settings.json on 2026-09-19 after lowering the spawn to Z=54 still fell to
z=3148 m. Spawn height is not the lever; timing is.

So: pause physics the instant RPC is up (the vehicles have not moved yet at that
point -- measured at z = -0.00 on 2026-09-23), then watch the drone's nadir depth
image. When the ground below renders at a finite, stable distance, the tile is
in; release physics and check the Husky actually comes to rest.

Run after launching the game, before anything else connects:
    herculesvenv/bin/python scripts/hold_until_cesium_ground.py
"""
import argparse
import math
import socket
import sys
import time

import numpy as np

sys.path.append("/home/holetown/hercules_ws/HERCULES/PythonClient")
import hercules_cosysairsim as airsim


def wait_port(port, timeout):
    end = time.time() + timeout
    while time.time() < end:
        s = socket.socket(); s.settimeout(0.5)
        ok = s.connect_ex(("127.0.0.1", port)) == 0
        s.close()
        if ok:
            return True
        time.sleep(0.2)
    return False


def ground_depth(drone):
    """Median depth (m) in the centre of the nadir view, or None if no ground."""
    r = drone.simGetImages([airsim.ImageRequest("3", airsim.ImageType.DepthPlanar,
                                                True, False)], vehicle_name="Drone1")[0]
    if not r.image_data_float or r.width == 0:
        return None
    d = np.asarray(r.image_data_float, dtype=np.float64).reshape(r.height, r.width)
    c = d[r.height // 2 - 40: r.height // 2 + 40, r.width // 2 - 40: r.width // 2 + 40]
    c = c[np.isfinite(c) & (c > 0) & (c < 1000)]
    return float(np.median(c)) if c.size > 100 else None


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--max-wait", type=float, default=240.0)
    ap.add_argument("--stable-polls", type=int, default=4)
    a = ap.parse_args()

    if not wait_port(41452, 180):
        print("RPC never came up"); sys.exit(1)
    car = airsim.CarClient(port=41452, timeout_value=10); car.confirmConnection()
    car.simPause(True)
    drone = airsim.MultirotorClient(port=41451, timeout_value=10); drone.confirmConnection()
    p0 = car.simGetVehiclePose("Husky1").position
    print(f"PAUSED at connect. Husky1 at ({p0.x_val:.2f}, {p0.y_val:.2f}, {p0.z_val:.3f})",
          flush=True)

    t0, stable, last = time.time(), 0, None
    while time.time() - t0 < a.max_wait:
        d = ground_depth(drone)
        el = time.time() - t0
        if d is None:
            print(f"  t={el:5.1f}s  no ground under the drone yet", flush=True)
            stable = 0
        else:
            same = last is not None and abs(d - last) < 0.05
            stable = stable + 1 if same else 1
            print(f"  t={el:5.1f}s  ground at {d:7.2f} m below the nadir camera"
                  f"{'  (stable)' if same else ''}", flush=True)
            last = d
            if stable >= a.stable_polls:
                break
        time.sleep(2.0)
    else:
        print("GAVE UP: ground never rendered while paused -- physics left PAUSED.")
        sys.exit(2)

    print("ground is in -- releasing physics", flush=True)
    car.simPause(False)
    rows = []
    for i in range(8):
        time.sleep(1.0)
        p = car.simGetVehiclePose("Husky1").position
        v = car.getCarState("Husky1").kinematics_estimated.linear_velocity
        s = math.sqrt(v.x_val ** 2 + v.y_val ** 2 + v.z_val ** 2)
        rows.append((p.z_val, s))
        print(f"  t={i + 1}s  Husky1 z={p.z_val:8.3f}  |v|={s:8.4f}", flush=True)

    fell = rows[-1][0] - p0.z_val
    if rows[-1][1] < 0.05 and abs(rows[-1][0] - rows[-3][0]) < 0.01 and fell < 20:
        print(f"LANDED: resting {fell:+.2f} m from spawn (NED, + is down)")
    else:
        car.simPause(True)
        print(f"NOT RESTING (moved {fell:+.1f} m, speed {rows[-1][1]:.2f}) -- physics PAUSED again")
        sys.exit(3)


if __name__ == "__main__":
    main()

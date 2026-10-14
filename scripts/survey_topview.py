#!/usr/bin/env python3
"""Fly the drone over survey points and capture top-down photo + depth for planning.

For each centre (NED x, y in the Husky frame) the drone glides to ~ALT m above
the Husky's ground, waits until it is genuinely still (speed < 0.05 m/s, tilt
< 0.3 deg -- there is no robot in view to correct position from, and 0.3 deg at
60 m is ~0.3 m), then captures the nadir Scene image and DepthPlanar array.

The map scale uses the MEASURED depth to the ground under the camera, not the
Husky's ground height: terrain away from the robot can sit higher or lower.

Each survey is written to OUT/<name>/ in the format
scripts/plan_routes_from_topview.py reads (top_scene.png, top_depth.npy,
top_meta.json). The drone returns to station over the Husky afterwards.
"""

if __package__:
    from .field.output_safety import guard_outputs, add_overwrite_argument
else:
    try:
        from field.output_safety import guard_outputs, add_overwrite_argument
    except ModuleNotFoundError:  # file-based test imports from the repository root
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument
import argparse
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

sys.path.append("/home/holetown/hercules_ws/HERCULES54/PythonClient")
import hercules_cosysairsim as airsim

OFF = (3.0, 0.0, -1.0)


def state(d):
    k = d.getMultirotorState("Drone1").kinematics_estimated
    o, v = k.orientation, k.linear_velocity
    tilt = math.degrees(math.acos(max(-1, min(1, 1 - 2 * (o.x_val ** 2 + o.y_val ** 2)))))
    return k.position, tilt, math.sqrt(v.x_val ** 2 + v.y_val ** 2 + v.z_val ** 2)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out", type=Path)
    ap.add_argument("--point", action="append", required=True, help="NAME:X:Y")
    ap.add_argument("--alt", type=float, default=60.0)
    ap.add_argument("--settle-timeout", type=float, default=90.0)
    ap.add_argument("--move-timeout", type=float, default=240.0,
                    help="seconds to reach each point (the RPC timeout of 20 s alone ends a join after ~100 m)")
    add_overwrite_argument(ap)
    a = ap.parse_args()
    guard_outputs([a.out], overwrite=a.overwrite)

    car = airsim.CarClient(port=41452, timeout_value=15); car.confirmConnection()
    d = airsim.MultirotorClient(port=41451, timeout_value=20); d.confirmConnection()
    h = car.simGetVehiclePose("Husky1").position
    for spec in a.point:
        name, cx, cy = spec.split(":"); cx, cy = float(cx), float(cy)
        out = a.out / name
        if out.exists():
            print(f"{name}: exists, skipping"); continue
        tz = h.z_val - a.alt - OFF[2]
        # 2026-10-02: join() returned when the 20 s RPC timeout expired, so points > ~100 m away were photographed
        # short of the target (e.g. asked N150 E0, got N87). Re-issue the move until within 1 m or --move-timeout.
        t_move = time.time()
        while True:
            try:
                d.moveToPositionAsync(cx - OFF[0], cy - OFF[1], tz, 5.0,
                                      drivetrain=airsim.DrivetrainType.MaxDegreeOfFreedom,
                                      yaw_mode=airsim.YawMode(False, 0.0), vehicle_name="Drone1").join()
            except Exception as exc:      # an RPC timeout during a long move: keep going
                print(f"{name}: move still running ({type(exc).__name__})", flush=True)
            p = d.simGetVehiclePose(vehicle_name="Drone1").position
            miss = math.dist((p.x_val, p.y_val, p.z_val), (cx - OFF[0], cy - OFF[1], tz))
            if miss < 1.0 or time.time() - t_move > a.move_timeout:
                break
        d.hoverAsync(vehicle_name="Drone1")
        t0 = time.time(); calm = 0
        while time.time() - t0 < a.settle_timeout:
            _, tilt, spd = state(d)
            calm = calm + 1 if (tilt < 0.3 and spd < 0.05) else 0
            if calm >= 4:
                break
            time.sleep(0.5)
        pos, tilt, spd = state(d)
        rs = d.simGetImages([airsim.ImageRequest("3", airsim.ImageType.Scene, False, True),
                             airsim.ImageRequest("3", airsim.ImageType.DepthPlanar, True, False)],
                            vehicle_name="Drone1")
        dep = np.asarray(rs[1].image_data_float, dtype=np.float32).reshape(rs[1].height, rs[1].width)
        c = dep[rs[1].height // 2 - 8: rs[1].height // 2 + 8, rs[1].width // 2 - 8: rs[1].width // 2 + 8]
        ground_alt = float(np.median(c[np.isfinite(c) & (c < 1000)]))
        out.mkdir(parents=True)
        (out / "top_scene.png").write_bytes(rs[0].image_data_uint8)
        np.save(out / "top_depth.npy", dep)
        g = (pos.x_val + OFF[0], pos.y_val + OFF[1], pos.z_val + OFF[2])
        meta = {"drone_global": g, "husky": [h.x_val, h.y_val, h.z_val],
                "alt_above_husky": ground_alt,
                "alt_source": "median DepthPlanar at image centre (ground under the camera)",
                "tilt_deg": tilt, "speed_m_s": spd, "settled": calm >= 4,
                "requested_centre": [cx, cy], "reached": miss < 1.0, "miss_m": round(miss, 2),
                "scene_wh": [rs[0].width, rs[0].height], "depth_wh": [rs[1].width, rs[1].height],
                "fov_deg": 60, "yaw_deg": 0.0}
        (out / "top_meta.json").write_text(json.dumps(meta, indent=1))
        print(f"{name}: centre ({g[0]:.1f},{g[1]:.1f}), {ground_alt:.1f} m above ground "
              f"(Husky ground ref {h.z_val - g[2]:.1f} m), tilt {tilt:.2f} deg, "
              f"{'settled' if calm >= 4 else 'NOT SETTLED'}"
              f"{'' if miss < 1.0 else f'; NOT REACHED: {miss:.1f} m from the requested point'}", flush=True)

    tz = h.z_val - 10.0 - OFF[2]
    d.moveToPositionAsync(h.x_val + 4.0 - OFF[0], h.y_val - OFF[1], tz, 5.0,
                          vehicle_name="Drone1").join()
    print("drone back on station over the Husky")


if __name__ == "__main__":
    main()

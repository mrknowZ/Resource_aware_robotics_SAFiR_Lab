#!/usr/bin/env python3
"""SIMULATION ONLY. Log the Husky's LiDAR in its own process (trajectory-outcome plan, Step 2: closest obstacle and
discovered area).

Like front_camera_logger.py, this runs beside drive_straight_capture.py with its own client, so the 20 Hz control loop
is not slowed by point-cloud transfers. Per scan with a NEW time stamp:
    <out>/lidar/<t>.npy        float32, N x 3, the points as getLidarData returns them minus all-zero rows
    <out>/lidar_pose.txt       one line: t  x y z  qw qx qy qz  (LidarData.pose of the SAME response)
Measured on this build (2026-10-01, results/20261001_step2_brake_logging/): every response holds 8192 slots, about 4400
real points and the rest exactly (0, 0, 0), which are dropped (they would read as an obstacle at 0 m); the points are in
the sensor's local frame, which turns with the vehicle (x forward, NED); LidarData.pose is all zeros, so the vehicle pose
(pose_world_frame.txt at the scan time) places the scan in the world.
where t = (LidarData.time_stamp - t0_ns) * 1e-9, the capture's shared simulator-clock origin. Scans whose time stamp
repeats the previous one are skipped (the sensor completes about RotationsPerSecond scans per second).
lidar_info.json records the sensor settings from ~/Documents/AirSim/settings.json (including DataFrame, which decides
whether points are in the sensor frame or the vehicle-inertial frame) and the counts.

Stops on SIGTERM/SIGINT or --duration. Read-only towards the vehicle: never sends controls.
The Unreal LiDAR ray loop once segfaulted in a foliage-dense forest scene (2026-09-22, see drive_straight_capture.py);
on RuralAustralia_Example_01 the same sensor ran enabled through every capture of 2026-09-30/10-01 without a crash.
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
import signal
import sys
import time
from pathlib import Path

import numpy as np

sys.path.append("/home/holetown/hercules_ws/HERCULES54/PythonClient")
import hercules_cosysairsim as airsim  # noqa: E402

STOP = False


def _stop(*_):
    global STOP
    STOP = True


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out", type=Path, help="folder (e.g. <capture>/Husky1)")
    ap.add_argument("--hz", type=float, default=10.0, help="polling rate; only new scans are written")
    ap.add_argument("--duration", type=float, default=300.0)
    ap.add_argument("--t0-ns", type=int, required=True, help="shared simulator-clock origin of the capture")
    ap.add_argument("--port", type=int, default=41452)
    ap.add_argument("--lidar", default="lidar", help="sensor name in settings.json")
    ap.add_argument("--vehicle", default="Husky1")
    add_overwrite_argument(ap)
    a = ap.parse_args()
    guard_outputs([a.out / n for n in ('lidar','lidar_pose.txt','lidar_info.json')], overwrite=a.overwrite)
    signal.signal(signal.SIGTERM, _stop); signal.signal(signal.SIGINT, _stop)
    car = airsim.CarClient(port=a.port); car.confirmConnection()
    (a.out / "lidar").mkdir(parents=True, exist_ok=True)
    try:
        sensor = json.loads((Path.home() / "Documents/AirSim/settings.json").read_text())["Vehicles"][a.vehicle][
            "Sensors"][a.lidar]
    except Exception as exc:
        sensor = {"unreadable": str(exc)}
    f = open(a.out / "lidar_pose.txt", "w")
    n = polls = empty = zeros_total = 0
    pts_total, last_ts, t_start, period = 0, None, time.time(), 1.0 / a.hz
    try:
        while not STOP and time.time() - t_start < a.duration:
            tick = time.time()
            d = car.getLidarData(lidar_name=a.lidar, vehicle_name=a.vehicle)
            polls += 1
            ts = int(d.time_stamp)
            if ts != last_ts:
                last_ts = ts
                pc = np.asarray(d.point_cloud, dtype=np.float32)
                pc = pc[: pc.size // 3 * 3].reshape(-1, 3)
                n_zero = int((~np.any(pc != 0, axis=1)).sum())
                zeros_total += n_zero
                pc = pc[np.any(pc != 0, axis=1)]
                if len(pc) == 0:
                    empty += 1
                else:
                    t = (ts - a.t0_ns) * 1e-9
                    np.save(a.out / "lidar" / f"{t:.6f}.npy", pc)
                    p, q = d.pose.position, d.pose.orientation
                    f.write(f"{t:.6f} {p.x_val:.6f} {p.y_val:.6f} {p.z_val:.6f} "
                            f"{q.w_val:.6f} {q.x_val:.6f} {q.y_val:.6f} {q.z_val:.6f}\n"); f.flush()
                    n += 1
                    pts_total += len(pc)
            rest = period - (time.time() - tick)
            if rest > 0:
                time.sleep(rest)
    finally:
        f.close()
        (a.out / "lidar_info.json").write_text(json.dumps({
            "lidar": a.lidar, "vehicle": a.vehicle, "settings": sensor, "t0_ns": a.t0_ns, "poll_hz": a.hz,
            "polls": polls, "scans_written": n, "empty_scans": empty, "zero_rows_dropped": zeros_total,
            "mean_points_per_scan": round(pts_total / n, 1) if n else 0,
            "files": "lidar/<t>.npy (float32 N x 3, as returned), lidar_pose.txt (t x y z qw qx qy qz, sensor pose)",
            "frame_note": "sensor-local frame turning with the vehicle (x forward, NED; verified 2026-10-01 with no "
                          "DataFrame setting); LidarData.pose was all zeros, use the vehicle pose at the scan time"},
            indent=1) + "\n")
        print(f"lidar logger: {n} scans ({empty} empty) from {polls} polls", flush=True)


if __name__ == "__main__":
    main()

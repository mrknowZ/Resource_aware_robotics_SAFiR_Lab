#!/usr/bin/env python3
"""SIMULATION ONLY, read-only. Save one Husky LiDAR scan and the vehicle pose, for the explorer's first live-map update.

Writes <out>.npz with points (N x 3, sensor frame turning with the vehicle, NED; all-zero rows dropped, as
lidar_logger.py) and pose = [north, east, down, yaw_rad] from simGetVehiclePose at the same moment.
Only getLidarData / simGetVehiclePose: never a control call. Run with the herculesvenv python.
Usage: lidar_snapshot.py --out experiments/<run>/lidar_start
"""
import argparse
import math
import sys

import numpy as np

sys.path.append("/home/holetown/hercules_ws/HERCULES54/PythonClient")
import hercules_cosysairsim as airsim  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
ap.add_argument("--out", required=True)
ap.add_argument("--vehicle", default="Husky1"); ap.add_argument("--lidar", default="lidar")
a = ap.parse_args()
c = airsim.CarClient(port=41452, timeout_value=5)
d = c.getLidarData(lidar_name=a.lidar, vehicle_name=a.vehicle)
p = c.simGetVehiclePose(vehicle_name=a.vehicle)
pts = np.asarray(d.point_cloud, np.float32).reshape(-1, 3)
pts = pts[np.any(pts != 0, axis=1)]
q = p.orientation
yaw = math.atan2(2 * (q.w_val * q.z_val + q.x_val * q.y_val), 1 - 2 * (q.y_val ** 2 + q.z_val ** 2))
np.savez(a.out, points=pts, pose=np.array([p.position.x_val, p.position.y_val, p.position.z_val, yaw]))
print(f"LIDAR_SNAPSHOT {a.out}.npz points {len(pts)}")

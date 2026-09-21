#!/usr/bin/env python3
"""Standalone IMU logger -- runs as its OWN PROCESS, not a thread.

Threads do not work for this. The simulated IMU ticks at 333.3 Hz, but
deserialising a LiDAR scan (8192 points) or a PNG in the capture process holds
the Python GIL long enough to starve a logging thread: measured 1469-3705
missed ticks per run, which leaves scattered dt gaps and makes the recording
unusable (ml.aerial_features rejects irregular sampling and the longest
gap-free stretch collapsed to ~0.4 s).

A separate process has its own interpreter and its own RPC connection, so
nothing the capture process does can block it.

Timestamps come from the sensor (time_stamp, nanoseconds), never the wall
clock: sensor dt is exactly 3.000 ms with jitter 0.000, whereas wall-clock
observation time measured 487x jitter. Only new samples are written; repeated
polls of an unchanged sample are skipped.
"""
import argparse
import sys
import time

sys.path.append("/home/holetown/hercules_ws/HERCULES/PythonClient")
import hercules_cosysairsim as airsim


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out_path")
    ap.add_argument("--duration", type=float, required=True)
    ap.add_argument("--vehicle", default="Husky1")
    ap.add_argument("--imu-name", default="imu")
    ap.add_argument("--port", type=int, default=41452)
    ap.add_argument("--pose-out", default=None,
                    help="also log vehicle pose here at --pose-hz. Pose must be "
                         "logged from this process too: when the capture loop "
                         "logged it alongside LiDAR/image grabs, intervals "
                         "stretched past max_pose_gap_s 10%% of the time, and "
                         "since a label window needs ~11 consecutive good "
                         "intervals that dropped valid windows to 0.7%%.")
    ap.add_argument("--pose-hz", type=float, default=5.0)
    args = ap.parse_args()

    client = airsim.CarClient(port=args.port)
    client.confirmConnection()

    rows = []
    poses = []
    last_ts = None
    t0 = time.time()
    next_pose = 0.0
    pose_dt = 1.0 / args.pose_hz
    while time.time() - t0 < args.duration:
        now = time.time() - t0
        if args.pose_out and now >= next_pose:
            next_pose += pose_dt
            try:
                pp = client.simGetVehiclePose(vehicle_name=args.vehicle)
                q = pp.orientation
                poses.append((now, pp.position.x_val, pp.position.y_val,
                              pp.position.z_val, q.w_val, q.x_val, q.y_val, q.z_val))
            except Exception:
                pass
        try:
            s = client.getImuData(imu_name=args.imu_name, vehicle_name=args.vehicle)
        except Exception:
            continue
        ts = int(s.time_stamp)
        if ts == last_ts:
            continue
        last_ts = ts
        la, av = s.linear_acceleration, s.angular_velocity
        rows.append((ts, la.x_val, la.y_val, la.z_val,
                     av.x_val, av.y_val, av.z_val))

    if rows:
        ts0 = rows[0][0]
        with open(args.out_path, "w") as fh:
            for r in rows:
                fh.write(" ".join(f"{v:.6f}" for v in
                                  ((r[0] - ts0) / 1e9,) + r[1:]) + "\n")
    if args.pose_out and poses:
        with open(args.pose_out, "w") as fh:
            for r in poses:
                fh.write(" ".join(f"{v:.6f}" for v in r) + "\n")
        print(f"imu_logger: wrote {len(poses)} poses to {args.pose_out}")
    print(f"imu_logger: wrote {len(rows)} samples to {args.out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

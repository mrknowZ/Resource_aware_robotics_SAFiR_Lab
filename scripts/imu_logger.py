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

ONE CLOCK FOR EVERY STREAM
--------------------------
Both streams are stamped with the SIMULATOR clock and rebased by a single
origin, ``--t0-ns``, supplied by the capture process. Previously the IMU was
rebased to its own first sample while pose used this process's wall clock and
the capture process used its own -- three unrelated origins. The pose subprocess
starts after its parent (interpreter start plus RPC connect, 1-2 s), so the
streams were offset by an unmeasured amount; at 0.87 m/s that is up to 1.7 m of
position error, comparable to the patch size itself. ml.aerial_features refuses
to build a dataset without evidence of a shared origin, and it is right to.

Pose is read from ``getCarState()``, which returns the pose in
``kinematics_estimated`` AND a simulator timestamp in the same response, so
there is no skew between the position and the time it is stamped with. A startup
self-check compares that pose against ``simGetVehiclePose`` and aborts if they
disagree, rather than assuming they are the same frame.
"""

if __package__:
    from .field.output_safety import guard_outputs, add_overwrite_argument
else:
    try:
        from field.output_safety import guard_outputs, add_overwrite_argument
    except ModuleNotFoundError:  # file-based test imports from the repository root
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument
import argparse
import math
import signal
import sys
import time
from pathlib import Path

sys.path.append("/home/holetown/hercules_ws/HERCULES54/PythonClient")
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
    ap.add_argument("--t0-ns", type=int, default=None,
                    help="shared simulator-clock origin in nanoseconds, supplied "
                         "by the capture process so every stream is rebased "
                         "identically. If omitted, the first observed simulator "
                         "timestamp is used and written to --t0-out.")
    ap.add_argument("--t0-out", default=None,
                    help="write the origin actually used here, so the caller can "
                         "record it as clock evidence")
    ap.add_argument("--poll-interval-s", type=float, default=0.0,
                    help="sleep between IMU polls. 0 = tight loop. A tight loop issues "
                         "~17k RPC calls/s and cut the game's frame rate -- and with it the "
                         "CPHusky's genuine IMU updates -- during captures (2026-09-24). The "
                         "IMU produces a sample every 3 ms, so 0.001 still sees each one.")
    ap.add_argument("--pose-tolerance-m", type=float, default=1e-3,
                    help="startup check: how far getCarState().kinematics_estimated "
                         "may differ from simGetVehiclePose before aborting. The two "
                         "calls are sequential, so a physics tick between them moves a "
                         "settling Husky by micrometres (UE 5.4: 2e-6 m aborted the old "
                         "1e-6 default, 2026-09-24). Corrupted kinematics are off by metres.")
    add_overwrite_argument(ap)
    args = ap.parse_args()
    guard_outputs([p for p in (args.out_path,args.pose_out,args.t0_out) if p], overwrite=args.overwrite)

    # 5 s RPC timeout: the default (3600 s) made a stopped simulator hang the
    # logger inside a call, so it never reached the write and a whole run's IMU
    # was lost (2026-09-24, Play stopped 20 s after the drive ended).
    client = airsim.CarClient(port=args.port, timeout_value=5)
    client.confirmConnection()

    # Verify the pose source before using it. getCarState() gives pose and
    # simulator timestamp in one response; simGetVehiclePose gives pose with no
    # timestamp. They must agree, or the timestamped pose is not the pose the
    # rest of the pipeline expects.
    _st = client.getCarState(args.vehicle)
    _vp = client.simGetVehiclePose(args.vehicle)
    _k = _st.kinematics_estimated
    _dp = math.dist((_vp.position.x_val, _vp.position.y_val, _vp.position.z_val),
                    (_k.position.x_val, _k.position.y_val, _k.position.z_val))
    _dq = max(abs(_vp.orientation.w_val - _k.orientation.w_val),
              abs(_vp.orientation.x_val - _k.orientation.x_val),
              abs(_vp.orientation.y_val - _k.orientation.y_val),
              abs(_vp.orientation.z_val - _k.orientation.z_val))
    if _dp > args.pose_tolerance_m or _dq > 1e-4:
        raise SystemExit(
            f"pose source mismatch: getCarState().kinematics_estimated differs "
            f"from simGetVehiclePose by {_dp:.6f} m / {_dq:.6f} quat. Refusing to "
            f"log a timestamped pose that is not the pipeline's pose.")

    t0_ns = args.t0_ns if args.t0_ns is not None else int(_st.timestamp)
    if args.t0_out:
        Path(args.t0_out).write_text(str(t0_ns) + "\n")
    print(f"imu_logger: simulator-clock origin t0_ns={t0_ns} "
          f"(pose source verified to {_dp:.2e} m)")

    rows = []
    poses = []
    t0 = time.time()
    # SIGTERM = "the drive is over": stop and write what we have. The capture
    # script sends it after the drive instead of waiting out --duration.
    stop = {"why": None}
    signal.signal(signal.SIGTERM, lambda *_: stop.update(why="SIGTERM"))
    try:
        _record(args, client, t0_ns, rows, poses, t0, stop)
    finally:
        _write(args, rows, poses, t0_ns, stop["why"])
    return 0


def _record(args, client, t0_ns, rows, poses, t0, stop):
    last_ts, next_pose, pose_dt, last_ok = None, 0.0, 1.0 / args.pose_hz, time.time()
    while time.time() - t0 < args.duration and stop["why"] is None:
        if time.time() - last_ok > 3.0:
            stop["why"] = "simulator unreachable for 3 s"
            break
        now = time.time() - t0
        if args.pose_out and now >= next_pose:
            next_pose += pose_dt
            try:
                cs = client.getCarState(args.vehicle)
                kp = cs.kinematics_estimated
                q = kp.orientation
                # Simulator clock, rebased by the shared origin -- not wall time.
                t_sim = (int(cs.timestamp) - t0_ns) * 1e-9
                poses.append((t_sim, kp.position.x_val, kp.position.y_val,
                              kp.position.z_val, q.w_val, q.x_val, q.y_val, q.z_val))
            except Exception:
                pass
        if args.poll_interval_s > 0:
            time.sleep(args.poll_interval_s)
        try:
            s = client.getImuData(imu_name=args.imu_name, vehicle_name=args.vehicle)
        except Exception:
            continue
        last_ok = time.time()
        ts = int(s.time_stamp)
        if ts == last_ts:
            continue
        last_ts = ts
        la, av = s.linear_acceleration, s.angular_velocity
        rows.append((ts, la.x_val, la.y_val, la.z_val,
                     av.x_val, av.y_val, av.z_val))


def _write(args, rows, poses, t0_ns, why):
    if why:
        print(f"imu_logger: stopped early ({why})")
    if rows:
        # Rebase by the SHARED origin, not this stream's first sample, so the IMU
        # and pose timelines have the same zero as the imagery.
        with open(args.out_path, "w") as fh:
            for r in rows:
                fh.write(" ".join(f"{v:.6f}" for v in
                                  ((r[0] - t0_ns) / 1e9,) + r[1:]) + "\n")
    if args.pose_out and poses:
        with open(args.pose_out, "w") as fh:
            for r in poses:
                fh.write(" ".join(f"{v:.6f}" for v in r) + "\n")
        print(f"imu_logger: wrote {len(poses)} poses to {args.pose_out}")
    print(f"imu_logger: wrote {len(rows)} samples to {args.out_path}")


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""SIMULATION ONLY. Log the Husky's front camera (Scene) in its own process, for the BEV branch.

Why a separate process: one 1280x720 front image takes ~150 ms over RPC (2026-10-01), which would stall the 20 Hz
control loop of drive_straight_capture.py. Like imu_logger.py, this runs beside the drive with its own client.

Per frame: <out>/front_rgb/<t>.png, where t = (ImageResponse.time_stamp - t0_ns) * 1e-9 (the capture's shared
simulator-clock origin), and one line in <out>/front_camera_pose.txt:
    t  x y z  qw qx qy qz        (camera pose in the session's AirSim NED frame, from the SAME ImageResponse)
plus front_camera_info.json (camera name, size, FOV from simGetCameraInfo). Stops on SIGTERM/SIGINT or --duration.
Read-only towards the vehicle: requests images only, never sends controls.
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

sys.path.append("/home/holetown/hercules_ws/HERCULES54/PythonClient")
import hercules_cosysairsim as airsim  # noqa: E402

STOP = False


def _stop(*_):
    global STOP
    STOP = True


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out", type=Path, help="folder (e.g. <capture>/Husky1)")
    ap.add_argument("--hz", type=float, default=2.0)
    ap.add_argument("--duration", type=float, default=300.0)
    ap.add_argument("--t0-ns", type=int, required=True, help="shared simulator-clock origin of the capture")
    ap.add_argument("--port", type=int, default=41452)
    ap.add_argument("--camera", default="front_center")
    ap.add_argument("--vehicle", default="Husky1")
    add_overwrite_argument(ap)
    a = ap.parse_args()
    guard_outputs([a.out / n for n in ('front_rgb','front_camera_info.json','front_camera_pose.txt')], overwrite=a.overwrite)
    signal.signal(signal.SIGTERM, _stop); signal.signal(signal.SIGINT, _stop)
    car = airsim.CarClient(port=a.port); car.confirmConnection()
    (a.out / "front_rgb").mkdir(parents=True, exist_ok=True)
    ci = car.simGetCameraInfo(a.camera, vehicle_name=a.vehicle)
    req = [airsim.ImageRequest(a.camera, airsim.ImageType.Scene, False, True)]
    first = car.simGetImages(req, vehicle_name=a.vehicle)[0]
    (a.out / "front_camera_info.json").write_text(json.dumps({
        "camera": a.camera, "vehicle": a.vehicle, "fov_deg": ci.fov, "width": first.width, "height": first.height,
        "t0_ns": a.t0_ns, "hz": a.hz, "pose_file": "front_camera_pose.txt",
        "pose_columns": "t x y z qw qx qy qz (camera, AirSim NED, from the same ImageResponse)",
        "camera_convention": "AirSim camera body: x forward (optical axis), y right, z down"}, indent=1) + "\n")
    print(f"front camera logger: {first.width}x{first.height}, FOV {ci.fov:.1f} deg, {a.hz} Hz -> {a.out}", flush=True)
    f = open(a.out / "front_camera_pose.txt", "w")
    n, t_start, period = 0, time.time(), 1.0 / a.hz
    try:
        while not STOP and time.time() - t_start < a.duration:
            tick = time.time()
            r = car.simGetImages(req, vehicle_name=a.vehicle)[0]
            if r.width > 0:
                t = (int(r.time_stamp) - a.t0_ns) * 1e-9
                (a.out / "front_rgb" / f"{t:.6f}.png").write_bytes(bytes(r.image_data_uint8))
                p, q = r.camera_position, r.camera_orientation
                f.write(f"{t:.6f} {p.x_val:.6f} {p.y_val:.6f} {p.z_val:.6f} "
                        f"{q.w_val:.6f} {q.x_val:.6f} {q.y_val:.6f} {q.z_val:.6f}\n"); f.flush()
                n += 1
            rest = period - (time.time() - tick)
            if rest > 0:
                time.sleep(rest)
    finally:
        f.close()
        print(f"front camera logger: {n} frames", flush=True)


if __name__ == "__main__":
    main()

#!/home/holetown/hercules_ws/herculesvenv/bin/python3
"""
coexistence_probe.py — Step 4: does the AirSim Husky/drone still spawn and
drive with the Cesium plugin active in the project?

Run against an already-Playing HERCULES session (RPC up on 41451/41452), e.g.
after `UnrealEditor Blocks.uproject /Game/CityMap -ExecCmds="Play" -windowed`.

Bounded, read-mostly, and deliberately conservative:
  - never calls simSetVehiclePose / reset on Husky1 (documented CPHusky editor
    SIGSEGV trigger -- memory/active-task-uav-terrain-awareness.md)
  - reuses the proven drive_distance() P-controller and 0.3 m/s target speed
    from HERCULES's own PythonClient/hero/data_collection/calibration_camimu_UGV.py
  - every wait/drive loop has a hard wall-clock timeout so a "trapped" vehicle
    (wheels spin, ~0 translation -- the documented CityMap/Cesium failure mode)
    is reported, not hung on

Prints a RESULT block; also saves one Husky front-camera and one Drone camera
snapshot (visual proof the vehicle is on/above the tile surface, not embedded).
"""

import argparse
import json
import os
import sys
import time

import numpy as np

sys.path.append("/home/holetown/hercules_ws/HERCULES54/PythonClient")
import setup_path  # noqa: E402
import hercules_cosysairsim as airsim  # noqa: E402

DRONE_PORT = 41451
HUSKY_PORT = 41452
HUSKY_NAME = "Husky1"
DRONE_NAME = "Drone1"

TARGET_SPEED = 0.3       # m/s -- HERCULES's own proven-stable value
KP = 1.0
DEADBAND = 0.02
MAX_THROTTLE = 0.5
DT = 0.05
DRIVE_DISTANCE_M = 2.0
DRIVE_TIMEOUT_S = 20.0    # if not reached by then -> report "trapped", don't hang
CONNECT_TIMEOUT_S = 150.0  # CityMap+Cesium is documented to run below real-time
TAKEOFF_TIMEOUT_S = 25.0


def log(msg):
    print(f"[COEXIST-PROBE {time.strftime('%H:%M:%S')}] {msg}", flush=True)


def wait_for_port(port, name, timeout):
    import socket
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=2):
                log(f"{name} RPC port {port} reachable after {time.time()-t0:.1f}s")
                return True
        except OSError:
            time.sleep(1.0)
    log(f"{name} RPC port {port} NOT reachable after {timeout:.0f}s")
    return False


def drive_distance_bounded(client, vehicle_name, distance_m, out):
    """HERCULES's own P-controller (calibration_camimu_UGV.py), with a hard
    wall-clock timeout so a trapped vehicle is detected, not hung on."""
    controls = airsim.CarControls()
    controls.is_manual_gear = True
    controls.manual_gear = 1 if distance_m >= 0 else -1
    controls.steering = 0.0
    controls.brake = 0.0

    start = client.simGetVehiclePose(vehicle_name=vehicle_name).position
    start_xy = np.array([start.x_val, start.y_val])
    target = abs(distance_m)
    t0 = time.time()
    traveled = 0.0
    samples = []

    while time.time() - t0 < DRIVE_TIMEOUT_S:
        state = client.getCarState(vehicle_name=vehicle_name)
        speed = state.speed
        signed_speed = speed * controls.manual_gear
        error = TARGET_SPEED - signed_speed
        controls.throttle = min(KP * error, MAX_THROTTLE) if error > DEADBAND else 0.0
        client.setCarControls(controls, vehicle_name=vehicle_name)
        time.sleep(DT)

        pos = client.simGetVehiclePose(vehicle_name=vehicle_name).position
        traveled = float(np.linalg.norm([pos.x_val - start_xy[0], pos.y_val - start_xy[1]]))
        if int(time.time() - t0) % 2 == 0:
            samples.append({"t": round(time.time() - t0, 2), "traveled_m": round(traveled, 3),
                             "speed_mps": round(speed, 3), "z": round(pos.z_val, 3)})
        if traveled >= target:
            break

    controls.throttle = 0.0
    controls.brake = 1.0
    client.setCarControls(controls, vehicle_name=vehicle_name)
    time.sleep(0.5)
    controls.brake = 0.0
    client.setCarControls(controls, vehicle_name=vehicle_name)

    out["drive_target_m"] = target
    out["drive_traveled_m"] = traveled
    out["drive_wall_seconds"] = round(time.time() - t0, 1)
    out["drive_trapped"] = traveled < 0.3 * target  # moved <30% of target -> trapped
    out["drive_samples"] = samples


def _write_ppm(path, rgb_arr):
    """Pure-Python binary PPM (P6) writer -- herculesvenv has no cv2/Pillow.
    Convert to PNG afterwards with plain system python3 (which does have cv2)."""
    h, w, _ = rgb_arr.shape
    with open(path, "wb") as f:
        f.write(f"P6\n{w} {h}\n255\n".encode("ascii"))
        f.write(rgb_arr.tobytes())


def snapshot(client, vehicle_name, camera_name, outdir, tag):
    try:
        imgs = client.simGetImages(
            [airsim.ImageRequest(camera_name, airsim.ImageType.Scene, False, False)],
            vehicle_name=vehicle_name)
        img = imgs[0]
        if img.width <= 0 or not img.image_data_uint8:
            return None
        arr = np.frombuffer(img.image_data_uint8, dtype=np.uint8).reshape(img.height, img.width, 3)
        path = os.path.join(outdir, f"{tag}.ppm")
        _write_ppm(path, arr)
        return path
    except Exception as e:  # noqa: BLE001
        log(f"snapshot({vehicle_name}/{camera_name}) failed: {e}")
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--outdir", default="/tmp/cesium_coexist_probe")
    args = ap.parse_args()
    os.makedirs(args.outdir, exist_ok=True)

    result = {"husky": {}, "drone": {}}

    if not wait_for_port(HUSKY_PORT, "Husky", CONNECT_TIMEOUT_S):
        result["fatal"] = "husky_port_unreachable"
        print("RESULT_JSON " + json.dumps(result))
        sys.exit(1)
    if not wait_for_port(DRONE_PORT, "Drone", CONNECT_TIMEOUT_S):
        result["fatal"] = "drone_port_unreachable"
        print("RESULT_JSON " + json.dumps(result))
        sys.exit(1)

    # timeout_value defaults to 3600s in hercules_cosysairsim -- a call into a
    # session that has already torn down (e.g. PIE ending under us) then blocks
    # for up to an hour instead of failing. Use a short RPC timeout instead.
    husky = airsim.CarClient(port=HUSKY_PORT, timeout_value=15)
    husky.confirmConnection()
    drone = airsim.MultirotorClient(port=DRONE_PORT, timeout_value=15)
    drone.confirmConnection()
    log("connected to both RPC servers")

    # ---- initial pose sanity (embedded-in-geometry check) ----
    hp0 = husky.simGetVehiclePose(vehicle_name=HUSKY_NAME).position
    dp0 = drone.simGetVehiclePose(vehicle_name=DRONE_NAME).position
    result["husky"]["initial_pos"] = [round(hp0.x_val, 2), round(hp0.y_val, 2), round(hp0.z_val, 2)]
    result["drone"]["initial_pos"] = [round(dp0.x_val, 2), round(dp0.y_val, 2), round(dp0.z_val, 2)]
    log(f"Husky1 initial NED pos = {result['husky']['initial_pos']}")
    log(f"Drone1 initial NED pos = {result['drone']['initial_pos']}")

    snapshot(husky, HUSKY_NAME, "front_center", args.outdir, "husky_front_before")
    snapshot(drone, DRONE_NAME, "0", args.outdir, "drone_front_before")

    # ---- Husky: short bounded forward drive ----
    husky.enableApiControl(True, vehicle_name=HUSKY_NAME)
    try:
        log(f"driving Husky1 forward {DRIVE_DISTANCE_M} m (target {TARGET_SPEED} m/s, "
            f"{DRIVE_TIMEOUT_S:.0f}s hard timeout)...")
        drive_distance_bounded(husky, HUSKY_NAME, DRIVE_DISTANCE_M, result["husky"])
        log(f"Husky1 drive result: traveled={result['husky']['drive_traveled_m']:.2f} m "
            f"of {DRIVE_DISTANCE_M} m in {result['husky']['drive_wall_seconds']:.1f}s "
            f"(trapped={result['husky']['drive_trapped']})")
    finally:
        husky.enableApiControl(False, vehicle_name=HUSKY_NAME)

    hp1 = husky.simGetVehiclePose(vehicle_name=HUSKY_NAME).position
    result["husky"]["final_pos"] = [round(hp1.x_val, 2), round(hp1.y_val, 2), round(hp1.z_val, 2)]
    snapshot(husky, HUSKY_NAME, "front_center", args.outdir, "husky_front_after")

    # ---- Drone: bounded takeoff + small climb ----
    drone.enableApiControl(True, vehicle_name=DRONE_NAME)
    try:
        drone.armDisarm(True, vehicle_name=DRONE_NAME)
        log(f"Drone1 takeoff ({TAKEOFF_TIMEOUT_S:.0f}s bound)...")
        t0 = time.time()
        drone.takeoffAsync(timeout_sec=TAKEOFF_TIMEOUT_S, vehicle_name=DRONE_NAME).join()
        result["drone"]["takeoff_wall_seconds"] = round(time.time() - t0, 1)
        dp1 = drone.simGetVehiclePose(vehicle_name=DRONE_NAME).position
        result["drone"]["post_takeoff_pos"] = [round(dp1.x_val, 2), round(dp1.y_val, 2), round(dp1.z_val, 2)]
        result["drone"]["climbed_m"] = round(dp0.z_val - dp1.z_val, 2)  # NED: up is negative z
        log(f"Drone1 post-takeoff NED pos = {result['drone']['post_takeoff_pos']} "
            f"(climbed {result['drone']['climbed_m']:.2f} m)")
        snapshot(drone, DRONE_NAME, "3", args.outdir, "drone_nadir_airborne")
        log("Drone1 landing...")
        drone.landAsync(timeout_sec=TAKEOFF_TIMEOUT_S, vehicle_name=DRONE_NAME).join()
        drone.armDisarm(False, vehicle_name=DRONE_NAME)
    finally:
        drone.enableApiControl(False, vehicle_name=DRONE_NAME)

    result["ok"] = True
    print("RESULT_JSON " + json.dumps(result))
    log("=== DONE ===")


if __name__ == "__main__":
    main()

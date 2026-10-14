#!/usr/bin/env python3
"""Launch the Cesium level standalone and land both vehicles on streamed ground.

WHY NOT PAUSE
-------------
A standalone launch drops the vehicles before any Cesium tile exists, so they
fall through the world. Pausing physics does not help: Cesium streams **no
tiles while the game is paused** (2026-09-24: 240 s paused, the front camera
showed only sky and void, nadir depth read 65504 everywhere).

WHAT THIS DOES INSTEAD
----------------------
Unreal time dilation (`slomo`) slows the world -- and the Husky's Chaos
physics -- while the engine keeps ticking, so Cesium keeps streaming in real
time. The Husky falls ~50x slower while the ground loads under it, then
dilation is restored and it lands.

The drone flies on AirSim's own physics, which slomo does not slow, so it
usually falls through before the ground exists. It is recovered afterwards:
placed above the Husky's ground, allowed to settle onto the surface, then taken
off normally. (Commanding a move straight after a teleport did not take hold
from the "landed" state and the drone dropped; a normal takeoff from the ground
did.)

Standalone also avoids the editor's background throttling, which held PIE at
~3.5 frames/s whenever the editor window was not focused.
"""
import argparse
import math
import socket
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

sys.path.append("/home/holetown/hercules_ws/HERCULES54/PythonClient")
import hercules_cosysairsim as airsim

UE = "/home/holetown/hercules_ws/UE_5.4/Engine/Binaries/Linux/UnrealEditor"  # UE 5.2 removed 2026-10-13
PROJECT = "/home/holetown/hercules_ws/HERCULES54/Unreal/Environments/Blocks/Blocks.uproject"
DRONE_OFF = (3.0, 0.0, -1.0)


def port_open(port):
    s = socket.socket(); s.settimeout(0.3)
    ok = s.connect_ex(("127.0.0.1", port)) == 0
    s.close()
    return ok


def ground_ahead(car):
    """Median depth (m) in the lower middle of the Husky's front camera, or None."""
    r = car.simGetImages([airsim.ImageRequest("front_center", airsim.ImageType.DepthPlanar,
                                              True, False)], vehicle_name="Husky1")[0]
    if not r.image_data_float or r.width == 0:
        return None
    d = np.asarray(r.image_data_float, dtype=np.float64).reshape(r.height, r.width)
    band = d[int(r.height * 0.65):, int(r.width * 0.3):int(r.width * 0.7)]
    band = band[np.isfinite(band) & (band > 0) & (band < 200)]
    return float(np.median(band)) if band.size > 50 else None


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--map", default="/Game/CityMapCalibrated")
    ap.add_argument("--log", type=Path, required=True)
    ap.add_argument("--dilation", type=float, default=0.02)
    ap.add_argument("--max-wait", type=float, default=240.0)
    ap.add_argument("--agl", type=float, default=10.0)
    ap.add_argument("--ue", default=UE, help="UnrealEditor binary (default UE 5.4)")
    ap.add_argument("--project", default=PROJECT, help="Blocks.uproject (default: the UE 5.4 HERCULES54 project)")
    ap.add_argument("--rpc-timeout", type=float, default=180.0,
                    help="seconds to wait for RPC; a first launch on a new engine compiles shaders for much longer")
    ap.add_argument("--ue-arg", action="append", default=[],
                    help="extra argument for UnrealEditor, repeatable. 2026-09-26: '-noraytracing' "
                         "(VulkanRHI switch) avoids the UE 5.4 crash 'Assertion failed: !IsImmediate() "
                         "|| IsInRenderingThread()' in FVulkanRayTracingScene, which killed the "
                         "standalone RA01 simulator after 20 min idle (and PIE on 2026-09-24)")
    a = ap.parse_args()

    if port_open(41452):
        print("a simulator is already serving RPC -- stop it first"); sys.exit(1)
    subprocess.Popen([a.ue, a.project, a.map, "-game", "-windowed", "-ResX=960", "-ResY=540",
                      "-stdout", "-FullStdOutLogOutput", *a.ue_arg],
                     stdout=a.log.open("w"), stderr=subprocess.STDOUT,
                     stdin=subprocess.DEVNULL, start_new_session=True)
    t0 = time.time()
    while not port_open(41452):
        if time.time() - t0 > a.rpc_timeout:
            print("RPC never came up"); sys.exit(1)
        time.sleep(0.1)
    car = airsim.CarClient(port=41452, timeout_value=15); car.confirmConnection()
    car.simRunConsoleCommand(f"slomo {a.dilation}")
    p0 = car.simGetVehiclePose("Husky1").position
    print(f"RPC up after {time.time() - t0:.1f}s; slomo {a.dilation} set; Husky at "
          f"z={p0.z_val:.3f}", flush=True)

    t1, stable, last = time.time(), 0, None
    while time.time() - t1 < a.max_wait:
        g = ground_ahead(car)
        z = car.simGetVehiclePose("Husky1").position.z_val
        if g is not None:
            same = last is not None and abs(g - last) < 0.2
            stable = stable + 1 if same else 1
            last = g
        else:
            stable = 0
        print(f"  t={time.time() - t1:5.1f}s  Husky z={z:8.3f}  ground ahead: "
              f"{'none' if g is None else f'{g:.1f} m'}", flush=True)
        if stable >= 4:
            break
        time.sleep(2.0)
    else:
        print("GROUND NEVER STREAMED IN -- left in slow motion"); sys.exit(2)

    time.sleep(5.0)                    # let collision meshes follow the render
    car.simRunConsoleCommand("slomo 1")
    rows = []
    for _ in range(8):
        time.sleep(1.0)
        p = car.simGetVehiclePose("Husky1").position
        rows.append((p.z_val, car.getCarState("Husky1").speed))
    z_end, spd_end = rows[-1]
    if abs(rows[-1][0] - rows[-3][0]) > 0.02 or abs(spd_end) > 0.05 or z_end - p0.z_val > 30:
        print(f"HUSKY NOT RESTING (z {z_end:.2f}, speed {spd_end:.2f}) -- check before use")
        sys.exit(3)
    h = car.simGetVehiclePose("Husky1").position
    print(f"Husky resting at ({h.x_val:.2f},{h.y_val:.2f},{h.z_val:.3f})", flush=True)

    # drone recovery: above the Husky's ground, settle, normal takeoff, climb
    d = airsim.MultirotorClient(port=41451, timeout_value=15); d.confirmConnection()
    loc = (h.x_val + 3.0 - DRONE_OFF[0], h.y_val - DRONE_OFF[1], h.z_val - 1.5 - DRONE_OFF[2])
    d.simSetVehiclePose(airsim.Pose(airsim.Vector3r(*loc), airsim.Quaternionr(0, 0, 0, 1)),
                        True, vehicle_name="Drone1")
    time.sleep(4.0)
    d.enableApiControl(True, "Drone1"); d.armDisarm(True, "Drone1")
    d.takeoffAsync(timeout_sec=15, vehicle_name="Drone1").join()
    tz = h.z_val - a.agl - DRONE_OFF[2]
    d.moveToPositionAsync(h.x_val + 3.0 - DRONE_OFF[0], h.y_val - DRONE_OFF[1], tz, 1.5,
                          vehicle_name="Drone1").join()
    time.sleep(3.0)
    k = d.getMultirotorState("Drone1").kinematics_estimated
    o = k.orientation
    tilt = math.degrees(math.acos(max(-1, min(1, 1 - 2 * (o.x_val ** 2 + o.y_val ** 2)))))
    agl = h.z_val - (k.position.z_val + DRONE_OFF[2])
    s0 = car.getImuData("imu", "Husky1").time_stamp; w0 = time.time(); time.sleep(3.0)
    rate = (car.getImuData("imu", "Husky1").time_stamp - s0) * 1e-9 / (time.time() - w0)
    print(f"Drone at {agl:.2f} m AGL, tilt {tilt:.1f} deg; AirSim clock/wall {rate:.3f}")
    print("READY")


if __name__ == "__main__":
    main()

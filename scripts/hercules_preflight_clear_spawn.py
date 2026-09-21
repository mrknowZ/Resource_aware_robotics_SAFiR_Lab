#!/usr/bin/env python3
"""Pre-flight step: clear Husky1/Drone1 from Cesium tile-collision embedding
at spawn before driving or recording anything.

Built 2026-09-17. Root cause: CityMapCalibrated's Cesium georeference height
was calibrated once (commit bc05835) for the settings.json spawn heights that
were live at the time (Drone1 Z=-10). Drone1's Z is now -20 in
pilot_leader_follower.json (a later, unrelated change), which re-submerges it
into tile collision geometry; Husky1 was already documented in that same
commit as "improved but not fixed" (still landing inside the tile mesh).
Confirmed live tonight via simGetCollisionInfo: both vehicles report
collided=True against Cesium3DTileset_0 immediately after spawn, and their
cameras show degenerate/placeholder geometry until nudged clear.

Rather than re-running the editor-side calibration script (which needs a
headless Unreal relaunch), this does the same thing capture_recorder.py
already does for Husky's "fell through floor" case: detect the bad state via
the API and correct the pose directly, every time, before anything else runs.

Moves the vehicle up (decreasing Z, confirmed empirically 2026-09-17: lower Z
= higher altitude in this world) in small steps until simGetCollisionInfo
reports clear, then lets it settle and re-checks it landed upright (a large,
careless single jump was observed to flip Husky onto its roof once, so this
uses small steps with a settle+recheck between each).
"""
import argparse
import math
import sys
import time

sys.path.append('/home/holetown/hercules_ws/HERCULES/PythonClient')
import hercules_cosysairsim as airsim


def roll_pitch_yaw_deg(q):
    sinr_cosp = 2 * (q.w_val * q.x_val + q.y_val * q.z_val)
    cosr_cosp = 1 - 2 * (q.x_val * q.x_val + q.y_val * q.y_val)
    roll = math.degrees(math.atan2(sinr_cosp, cosr_cosp))
    sinp = 2 * (q.w_val * q.y_val - q.z_val * q.x_val)
    pitch = math.degrees(math.asin(max(-1, min(1, sinp))))
    siny_cosp = 2 * (q.w_val * q.z_val + q.x_val * q.y_val)
    cosy_cosp = 1 - 2 * (q.y_val * q.y_val + q.z_val * q.z_val)
    yaw = math.degrees(math.atan2(siny_cosp, cosy_cosp))
    return roll, pitch, yaw


def clear_vehicle(client, name, step_m=1.5, max_steps=20, settle_s=1.0):
    for i in range(max_steps):
        col = client.simGetCollisionInfo(vehicle_name=name)
        if not col.has_collided:
            break
        p = client.simGetVehiclePose(vehicle_name=name)
        nudged = airsim.Pose(
            airsim.Vector3r(p.position.x_val, p.position.y_val, p.position.z_val - step_m),
            p.orientation)
        client.simSetVehiclePose(nudged, True, vehicle_name=name)
        time.sleep(settle_s)

    p = client.simGetVehiclePose(vehicle_name=name)
    col = client.simGetCollisionInfo(vehicle_name=name)
    roll, pitch, yaw = roll_pitch_yaw_deg(p.orientation)
    upright = abs(roll) < 30 and abs(pitch) < 30
    return {
        "name": name,
        "steps_used": i + 1 if 'i' in dir() else 0,
        "pos": (p.position.x_val, p.position.y_val, p.position.z_val),
        "collided": col.has_collided,
        "roll": roll, "pitch": pitch, "yaw": yaw,
        "upright": upright,
    }


def main():
    ap = argparse.ArgumentParser(description="Clear Husky1/Drone1 from tile-collision embedding at spawn")
    ap.add_argument("--step-m", type=float, default=1.5)
    ap.add_argument("--max-steps", type=int, default=20)
    args = ap.parse_args()

    c = airsim.MultirotorClient()
    c.confirmConnection()

    results = []
    for vehicle in ("Drone1", "Husky1"):
        r = clear_vehicle(c, vehicle, step_m=args.step_m, max_steps=args.max_steps)
        results.append(r)
        status = "OK" if (not r["collided"] and r["upright"]) else "NEEDS ATTENTION"
        print(f"{r['name']}: pos={tuple(round(v,3) for v in r['pos'])} "
              f"collided={r['collided']} roll={r['roll']:.1f} pitch={r['pitch']:.1f} "
              f"upright={r['upright']} steps={r['steps_used']} -- {status}")

    bad = [r for r in results if r["collided"] or not r["upright"]]
    if bad:
        print(f"\n{len(bad)} vehicle(s) still not clear/upright -- do not proceed with a capture yet.")
        sys.exit(1)
    print("\nBoth vehicles clear of tile collision and upright. Safe to proceed.")


if __name__ == "__main__":
    main()

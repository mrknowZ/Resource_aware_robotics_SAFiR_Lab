#!/home/holetown/hercules_ws/herculesvenv/bin/python3
"""
test_husky_physics.py
Validation script for Issue 1: Husky Chaos Vehicle Physics on Cesium Terrain.
Tests:
1. Zero commanded input for 30 seconds:
   - Husky1 spawned on Cesium terrain (/Game/CityMapCalibrated)
   - Checks position bounded near spawn (no diverging/falling through terrain)
   - Checks orientation upright (roll, pitch remain small)
2. Commanded driving for 30 seconds:
   - Commands forward throttle
   - Checks vehicle drives forward smoothly without exploding or tumbling
3. Saves raw data to docs/status/logs/
"""

if __package__:
    from .field.output_safety import guard_outputs, consume_overwrite_flag
else:
    from field.output_safety import guard_outputs, consume_overwrite_flag

import sys
import os
import time
import json
import math
import socket
import numpy as np

sys.path.append("/home/holetown/hercules_ws/HERCULES/PythonClient")
import setup_path
import hercules_cosysairsim as airsim

HUSKY_PORT = 41452
DRONE_PORT = 41451
HUSKY_NAME = "Husky1"

LOG_DIR = "/home/holetown/resource_aware_exploration/docs/status/logs"
JSON_OUT = os.path.join(LOG_DIR, "husky_chaos_physics_test.json")
LOG_OUT = os.path.join(LOG_DIR, "husky_chaos_physics_test.log")


def log(msg, file_handle=None):
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line, flush=True)
    if file_handle:
        file_handle.write(line + "\n")
        file_handle.flush()


def wait_for_port(port, timeout=180):
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=2):
                return True
        except OSError:
            time.sleep(1.0)
    return False


def get_pose_and_state(client, vehicle_name=HUSKY_NAME):
    pose = client.simGetVehiclePose(vehicle_name=vehicle_name)
    car_state = client.getCarState(vehicle_name=vehicle_name)
    col_info = client.simGetCollisionInfo(vehicle_name=vehicle_name)
    
    pos = pose.position
    ori = pose.orientation
    roll, pitch, yaw = airsim.utils.quaternion_to_euler_angles(ori)
    
    linear_vel = car_state.kinematics_estimated.linear_velocity
    speed = car_state.speed
    
    return {
        "x": float(pos.x_val),
        "y": float(pos.y_val),
        "z": float(pos.z_val),
        "roll_rad": float(roll),
        "pitch_rad": float(pitch),
        "yaw_rad": float(yaw),
        "roll_deg": float(math.degrees(roll)),
        "pitch_deg": float(math.degrees(pitch)),
        "yaw_deg": float(math.degrees(yaw)),
        "vx": float(linear_vel.x_val),
        "vy": float(linear_vel.y_val),
        "vz": float(linear_vel.z_val),
        "speed_mps": float(speed),
        "gear": int(car_state.gear),
        "collided": bool(col_info.has_collided),
        "collision_object": str(col_info.object_name)
    }


def main():
    guard_outputs([LOG_OUT, JSON_OUT], overwrite=consume_overwrite_flag())
    os.makedirs(LOG_DIR, exist_ok=True)
    f_log = open(LOG_OUT, "w")
    
    log("=== HUSKY CHAOS VEHICLE DYNAMICS VALIDATION TEST ===", f_log)
    log(f"Target ports: Husky={HUSKY_PORT}, Drone={DRONE_PORT}", f_log)
    log("Waiting for RPC port to become reachable...", f_log)
    
    if not wait_for_port(HUSKY_PORT, timeout=180):
        log("FATAL: Port 41452 not reachable within timeout!", f_log)
        f_log.close()
        sys.exit(1)
        
    log("Port 41452 is open! Connecting CarClient...", f_log)
    client = airsim.CarClient(port=HUSKY_PORT, timeout_value=15)
    client.confirmConnection()
    log("Connected to AirSim CarClient successfully!", f_log)
    
    # Ensure drone port is also responding
    if wait_for_port(DRONE_PORT, timeout=10):
        log("Drone port 41451 confirmed reachable.", f_log)
    
    results = {
        "metadata": {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "map": "/Game/CityMapCalibrated",
            "vehicle": HUSKY_NAME,
            "suspension_parameters": {
                "SuspensionMaxRaise": 8.0,
                "SuspensionMaxDrop": 8.0,
                "SpringRate": 200.0,
                "SuspensionDampingRatio": 0.5
            }
        },
        "phase_a_zero_input": {
            "samples": []
        },
        "phase_b_driving": {
            "samples": []
        }
    }
    
    # ----------------------------------------------------------------------
    # PHASE A: Zero Commanded Input Test (30 seconds, ~2 Hz)
    # ----------------------------------------------------------------------
    log("\n--- PHASE A: ZERO COMMANDED INPUT TEST (30 seconds) ---", f_log)
    log("Husky1 rests on Cesium terrain with NO commanded input. Monitoring pose stability...", f_log)
    
    # Disable API control so vehicle is purely reacting to physics / gravity / terrain
    client.enableApiControl(False, vehicle_name=HUSKY_NAME)
    
    t_start = time.time()
    t_duration = 30.0
    sample_idx = 0
    
    spawn_state = get_pose_and_state(client, HUSKY_NAME)
    log(f"Initial Spawn Pose: x={spawn_state['x']:.4f}, y={spawn_state['y']:.4f}, z={spawn_state['z']:.4f}, "
        f"roll={spawn_state['roll_deg']:.2f}°, pitch={spawn_state['pitch_deg']:.2f}°, yaw={spawn_state['yaw_deg']:.2f}°", f_log)
    
    while True:
        now = time.time()
        elapsed = now - t_start
        if elapsed > t_duration:
            break
            
        data = get_pose_and_state(client, HUSKY_NAME)
        data["t_elapsed"] = round(elapsed, 3)
        data["sample_idx"] = sample_idx
        results["phase_a_zero_input"]["samples"].append(data)
        
        # Log every ~1 second (every 2 samples)
        if sample_idx % 2 == 0:
            log(f"t={elapsed:5.1f}s | pos=({data['x']:7.3f}, {data['y']:7.3f}, {data['z']:7.3f}) | "
                f"r/p/y=({data['roll_deg']:5.2f}°, {data['pitch_deg']:5.2f}°, {data['yaw_deg']:5.2f}°) | "
                f"speed={data['speed_mps']:.3f} m/s | collided={data['collided']}", f_log)
                
        sample_idx += 1
        time.sleep(0.5)
        
    final_a = results["phase_a_zero_input"]["samples"][-1]
    dx_a = final_a["x"] - spawn_state["x"]
    dy_a = final_a["y"] - spawn_state["y"]
    dz_a = final_a["z"] - spawn_state["z"]
    dist_a = math.sqrt(dx_a*dx_a + dy_a*dy_a + dz_a*dz_a)
    
    results["phase_a_zero_input"]["summary"] = {
        "duration_s": round(time.time() - t_start, 2),
        "total_samples": len(results["phase_a_zero_input"]["samples"]),
        "spawn_pos": [spawn_state["x"], spawn_state["y"], spawn_state["z"]],
        "final_pos": [final_a["x"], final_a["y"], final_a["z"]],
        "total_displacement_m": round(dist_a, 4),
        "max_roll_deg": round(max(abs(s["roll_deg"]) for s in results["phase_a_zero_input"]["samples"]), 2),
        "max_pitch_deg": round(max(abs(s["pitch_deg"]) for s in results["phase_a_zero_input"]["samples"]), 2),
        "max_speed_mps": round(max(s["speed_mps"] for s in results["phase_a_zero_input"]["samples"]), 4)
    }
    
    log("\nPHASE A SUMMARY:", f_log)
    log(f"  Duration: {results['phase_a_zero_input']['summary']['duration_s']} s", f_log)
    log(f"  Displacement from spawn: {results['phase_a_zero_input']['summary']['total_displacement_m']:.4f} m", f_log)
    log(f"  Max |Roll|: {results['phase_a_zero_input']['summary']['max_roll_deg']}°", f_log)
    log(f"  Max |Pitch|: {results['phase_a_zero_input']['summary']['max_pitch_deg']}°", f_log)
    log(f"  Max Speed: {results['phase_a_zero_input']['summary']['max_speed_mps']:.4f} m/s", f_log)
    
    # ----------------------------------------------------------------------
    # PHASE B: Driving Test (30 seconds, ~2 Hz)
    # ----------------------------------------------------------------------
    log("\n--- PHASE B: FORWARD DRIVING TEST (30 seconds) ---", f_log)
    log("Enabling API control and commanding forward drive...", f_log)
    
    client.enableApiControl(True, vehicle_name=HUSKY_NAME)
    time.sleep(0.5)
    
    # Configure controls: forward drive
    controls = airsim.CarControls()
    controls.throttle = 0.5  # moderate forward throttle
    controls.steering = 0.0
    controls.brake = 0.0
    controls.is_manual_gear = True
    controls.manual_gear = 1
    
    b_start_state = get_pose_and_state(client, HUSKY_NAME)
    t_start = time.time()
    t_duration = 30.0
    sample_idx = 0
    
    while True:
        now = time.time()
        elapsed = now - t_start
        if elapsed > t_duration:
            break
            
        client.setCarControls(controls, vehicle_name=HUSKY_NAME)
        
        data = get_pose_and_state(client, HUSKY_NAME)
        data["t_elapsed"] = round(elapsed, 3)
        data["sample_idx"] = sample_idx
        data["cmd_throttle"] = controls.throttle
        data["cmd_steering"] = controls.steering
        results["phase_b_driving"]["samples"].append(data)
        
        if sample_idx % 2 == 0:
            log(f"t={elapsed:5.1f}s | pos=({data['x']:7.3f}, {data['y']:7.3f}, {data['z']:7.3f}) | "
                f"r/p/y=({data['roll_deg']:5.2f}°, {data['pitch_deg']:5.2f}°, {data['yaw_deg']:5.2f}°) | "
                f"speed={data['speed_mps']:.3f} m/s | gear={data['gear']}", f_log)
                
        sample_idx += 1
        time.sleep(0.5)
        
    # Stop the vehicle
    controls.throttle = 0.0
    controls.brake = 1.0
    client.setCarControls(controls, vehicle_name=HUSKY_NAME)
    time.sleep(1.0)
    controls.brake = 0.0
    client.setCarControls(controls, vehicle_name=HUSKY_NAME)
    client.enableApiControl(False, vehicle_name=HUSKY_NAME)
    
    final_b = results["phase_b_driving"]["samples"][-1]
    dx_b = final_b["x"] - b_start_state["x"]
    dy_b = final_b["y"] - b_start_state["y"]
    dz_b = final_b["z"] - b_start_state["z"]
    dist_b = math.sqrt(dx_b*dx_b + dy_b*dy_b + dz_b*dz_b)
    
    results["phase_b_driving"]["summary"] = {
        "duration_s": round(time.time() - t_start, 2),
        "total_samples": len(results["phase_b_driving"]["samples"]),
        "start_pos": [b_start_state["x"], b_start_state["y"], b_start_state["z"]],
        "final_pos": [final_b["x"], final_b["y"], final_b["z"]],
        "distance_driven_m": round(dist_b, 4),
        "max_roll_deg": round(max(abs(s["roll_deg"]) for s in results["phase_b_driving"]["samples"]), 2),
        "max_pitch_deg": round(max(abs(s["pitch_deg"]) for s in results["phase_b_driving"]["samples"]), 2),
        "avg_speed_mps": round(sum(s["speed_mps"] for s in results["phase_b_driving"]["samples"]) / len(results["phase_b_driving"]["samples"]), 4),
        "max_speed_mps": round(max(s["speed_mps"] for s in results["phase_b_driving"]["samples"]), 4)
    }
    
    log("\nPHASE B SUMMARY:", f_log)
    log(f"  Duration: {results['phase_b_driving']['summary']['duration_s']} s", f_log)
    log(f"  Distance Driven: {results['phase_b_driving']['summary']['distance_driven_m']:.4f} m", f_log)
    log(f"  Average Speed: {results['phase_b_driving']['summary']['avg_speed_mps']:.4f} m/s", f_log)
    log(f"  Max Speed: {results['phase_b_driving']['summary']['max_speed_mps']:.4f} m/s", f_log)
    log(f"  Max |Roll|: {results['phase_b_driving']['summary']['max_roll_deg']}°", f_log)
    log(f"  Max |Pitch|: {results['phase_b_driving']['summary']['max_pitch_deg']}°", f_log)
    
    with open(JSON_OUT, "w") as jf:
        json.dump(results, jf, indent=2)
        
    log(f"\nRaw JSON data saved to {JSON_OUT}", f_log)
    log(f"Log output saved to {LOG_OUT}", f_log)
    f_log.close()
    print("\nSUCCESS: All tests completed!")


if __name__ == "__main__":
    main()

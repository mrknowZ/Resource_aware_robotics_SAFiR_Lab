#!/usr/bin/env python3
import argparse
import os
import time
from pathlib import Path

# Add AirSim python client to path
import sys
sys.path.append('/home/holetown/hercules_ws/HERCULES/PythonClient')
import hercules_cosysairsim as airsim

def main():
    parser = argparse.ArgumentParser(description="Record HERCULES capture data")
    parser.add_argument("--outdir", type=str, required=True, help="Output root directory")
    parser.add_argument("--duration", type=float, default=10.0, help="Duration to record in seconds")
    parser.add_argument("--hz", type=float, default=20.0, help="Recording frequency (Hz)")
    args = parser.parse_args()

    outdir = Path(args.outdir)
    husky_dir = outdir / "Husky1"
    drone_dir = outdir / "Drone1"
    drone_rgb_dir = drone_dir / "rgb"

    husky_dir.mkdir(parents=True, exist_ok=True)
    drone_rgb_dir.mkdir(parents=True, exist_ok=True)

    client = airsim.MultirotorClient()
    client.confirmConnection()

    # Rescue Husky if it fell through the floor
    husky_pose = client.simGetVehiclePose(vehicle_name="Husky1")
    if husky_pose.position.x_val < -1000 or husky_pose.position.z_val > 100 or husky_pose.position.z_val < -1000:
        print("Husky fell through floor! Rescuing...")
        husky_pose.position.x_val = 0.0
        husky_pose.position.y_val = 0.0
        husky_pose.position.z_val = -2.0
        client.simSetVehiclePose(husky_pose, True, vehicle_name="Husky1")
        time.sleep(2)

    print("Taking off Drone1 to avoid negative z_ned...")
    client.enableApiControl(True, "Drone1")
    client.armDisarm(True, "Drone1")
    client.takeoffAsync(vehicle_name="Drone1")
    time.sleep(2)
    client.moveToZAsync(-10.0, 3.0, vehicle_name="Drone1")
    
    print("Waiting for Drone1 to reach safe altitude...")
    while True:
        pose = client.simGetVehiclePose(vehicle_name="Drone1")
        if pose.position.z_val < -8.0:
            break
        time.sleep(0.5)
    print("Drone1 is airborne!")

    print(f"Recording to {outdir} for {args.duration}s at {args.hz}Hz...")

    start_real_time = time.time()
    dt = 1.0 / args.hz

    # Open files
    with open(husky_dir / "imu.txt", "w") as f_husky_imu, \
         open(husky_dir / "pose_world_frame.txt", "w") as f_husky_pose, \
         open(drone_dir / "pose_world_frame.txt", "w") as f_drone_pose:

        first_t = None

        while (time.time() - start_real_time) < args.duration:
            loop_start = time.time()
            
            # Note: AirSim getMultirotorState() returns state containing timestamp
            # But the requirement asks for synchronized simulation clock if possible.
            # Using the AirSim timestamp.
            
            # Husky1 is a CPHusky ground vehicle. This "Hero" SimMode runs TWO separate
            # RPC servers -- MultirotorRpcLibServer (port 41451, this `client`) and
            # CarRpcLibServer (port 41452, see hercules_ros_bridge.py's husky_client).
            # getMultirotorState()/getCarState() are each only bound on their own server,
            # so calling either one for Husky1 over this Drone1-connected client fails
            # (getMultirotorState returned garbage: constant ~-3.4e26 position on every
            # sample, 2026-09-17; getCarState raised "could not find function"). Opening a
            # second CarClient just for this would work too, but simGetVehiclePose() is a
            # common VehicleClient API present on both servers and already returns correct,
            # verified-real position/orientation for Husky1 over this same connection.
            husky_pose_now = client.simGetVehiclePose(vehicle_name="Husky1")
            drone_state = client.getMultirotorState(vehicle_name="Drone1")
            husky_imu = client.getImuData(imu_name="imu", vehicle_name="Husky1")

            # simGetVehiclePose has no timestamp field, so use Drone1's (a real multirotor,
            # so getMultirotorState is the correct call for it) as the shared clock.
            current_t_ns = drone_state.timestamp
            if first_t is None:
                first_t = current_t_ns

            t = (current_t_ns - first_t) / 1e9

            # Husky IMU
            # t ax ay az gx gy gz
            ax, ay, az = husky_imu.linear_acceleration.x_val, husky_imu.linear_acceleration.y_val, husky_imu.linear_acceleration.z_val
            gx, gy, gz = husky_imu.angular_velocity.x_val, husky_imu.angular_velocity.y_val, husky_imu.angular_velocity.z_val
            f_husky_imu.write(f"{t:.6f} {ax:.6f} {ay:.6f} {az:.6f} {gx:.6f} {gy:.6f} {gz:.6f}\n")

            # Husky Pose
            # t px py pz qw qx qy qz
            hp = husky_pose_now.position
            hq = husky_pose_now.orientation
            f_husky_pose.write(f"{t:.6f} {hp.x_val:.6f} {hp.y_val:.6f} {hp.z_val:.6f} {hq.w_val:.6f} {hq.x_val:.6f} {hq.y_val:.6f} {hq.z_val:.6f}\n")

            # Drone Pose
            dp = drone_state.kinematics_estimated.position
            dq = drone_state.kinematics_estimated.orientation
            f_drone_pose.write(f"{t:.6f} {dp.x_val:.6f} {dp.y_val:.6f} {dp.z_val:.6f} {dq.w_val:.6f} {dq.x_val:.6f} {dq.y_val:.6f} {dq.z_val:.6f}\n")

            # Drone Image (camera_name="3" for nadir, image_type=0 for Scene)
            responses = client.simGetImages([airsim.ImageRequest("3", airsim.ImageType.Scene, False, True)], vehicle_name="Drone1")
            if responses and len(responses) > 0:
                resp = responses[0]
                img_path = drone_rgb_dir / f"{t:.6f}.png"
                with open(img_path, "wb") as f_img:
                    f_img.write(resp.image_data_uint8)

            elapsed = time.time() - loop_start
            sleep_time = dt - elapsed
            if sleep_time > 0:
                time.sleep(sleep_time)

    print("Recording finished.")

if __name__ == "__main__":
    main()

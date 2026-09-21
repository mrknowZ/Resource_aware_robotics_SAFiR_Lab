import sys, os, time, math, io
sys.path.append("/home/holetown/hercules_ws/HERCULES/PythonClient")
import setup_path
import hercules_cosysairsim as airsim

car = airsim.CarClient(port=41452)
car.confirmConnection()
drone = airsim.MultirotorClient(port=41451)
drone.confirmConnection()

hp = car.simGetVehiclePose("Husky1")
dp = drone.simGetVehiclePose("Drone1")
hr, hpitch, hyaw = airsim.utils.quaternion_to_euler_angles(hp.orientation)
dr, dpitch, dyaw = airsim.utils.quaternion_to_euler_angles(dp.orientation)

print(f"Husky1: pos=({hp.position.x_val:.3f}, {hp.position.y_val:.3f}, {hp.position.z_val:.3f}) r={math.degrees(hr):.2f} p={math.degrees(hpitch):.2f} y={math.degrees(hyaw):.2f}")
print(f"Drone1: pos=({dp.position.x_val:.3f}, {dp.position.y_val:.3f}, {dp.position.z_val:.3f}) r={math.degrees(dr):.2f} p={math.degrees(dpitch):.2f} y={math.degrees(dyaw):.2f}")

# Check Drone collision & landed state
d_state = drone.getMultirotorState("Drone1")
d_col = drone.simGetCollisionInfo("Drone1")
h_col = car.simGetCollisionInfo("Husky1")
print(f"Drone landed_state={d_state.landed_state}, collided={d_col.has_collided}, col_obj={d_col.object_name}")
print(f"Husky collided={h_col.has_collided}, col_obj={h_col.object_name}")

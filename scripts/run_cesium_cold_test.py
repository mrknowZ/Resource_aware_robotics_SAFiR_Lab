import sys, time, io, math
sys.path.append('/home/holetown/hercules_ws/HERCULES/PythonClient')
import hercules_cosysairsim as airsim
import numpy as np
from PIL import Image

def get_image(c, vehicle_name, camera_name):
    res = c.simGetImages([airsim.ImageRequest(camera_name, airsim.ImageType.Scene)], vehicle_name=vehicle_name)
    img = Image.open(io.BytesIO(res[0].image_data_uint8)).convert('RGB')
    return np.array(img), img

def main():
    print("=== NON-CONFOUNDED CESIUM CAMERA REGISTRATION EXPERIMENT ===")
    c = airsim.VehicleClient(port=41451)
    c.confirmConnection()

    # Deregister any existing cameras first
    c.simRunConsoleCommand("py /tmp/cesium_deregister.py")
    time.sleep(1.0)

    # 1. Teleport Drone1 to cold location (250m East, 250m North, 40m altitude, facing yaw=180)
    target_pos = airsim.Vector3r(250.0, 250.0, -40.0) # NED: -40m is 40m altitude
    target_ori = airsim.euler_to_quaternion(0.0, 0.0, math.radians(180.0))
    c.simSetVehiclePose(airsim.Pose(target_pos, target_ori), True, "Drone1")
    time.sleep(2.0)

    actual_pose = c.simGetVehiclePose("Drone1")
    print(f"Drone1 placed at: pos=({actual_pose.position.x_val:.1f}, {actual_pose.position.y_val:.1f}, {actual_pose.position.z_val:.1f})")

    # 2. Capture Cold Baseline (Unregistered)
    print("\n--- PHASE 1: UNREGISTERED BASELINE CAPTURE ---")
    arr_baseline, img_baseline = get_image(c, "Drone1", "0")
    img_baseline.save("/home/holetown/resource_aware_exploration/docs/status/logs/cold_baseline_drone1.png")
    mean_base = arr_baseline.mean(axis=(0,1))
    std_base = arr_baseline.std(axis=(0,1))
    unique_base = len(np.unique(arr_baseline.reshape(-1, 3), axis=0))
    print(f"Baseline shape: {arr_baseline.shape}")
    print(f"Baseline RGB mean: {mean_base}")
    print(f"Baseline RGB std:  {std_base}")
    print(f"Baseline Unique colors: {unique_base}")

    # 3. Register cameras with CesiumCameraManager
    print("\n--- PHASE 2: REGISTERING CAMERAS WITH CESIUM ---")
    c.simRunConsoleCommand("py /tmp/cesium_register.py")
    time.sleep(1.5)
    with open('/tmp/unreal_rpc_out.txt', 'r') as f:
        print(f.read())

    # 4. Monitor LoadProgress
    print("Monitoring Cesium LoadProgress over time:")
    progress_log = []
    t0 = time.time()
    for i in range(15): # up to 45 seconds
        c.simRunConsoleCommand("py /tmp/cesium_poll_progress.py")
        time.sleep(1.0)
        try:
            with open('/tmp/unreal_rpc_out.txt', 'r') as f:
                val = float(f.read().strip())
        except Exception:
            val = -1.0
        elapsed = time.time() - t0
        print(f"  t={elapsed:4.1f}s | Tileset LoadProgress = {val:.1f}%")
        progress_log.append((elapsed, val))
        if val >= 99.9 and i >= 3:
            print("Tileset reached 100% load progress!")
            break
        time.sleep(2.0)

    # 5. Capture Post-Registration
    print("\n--- PHASE 3: POST-REGISTRATION CAPTURE ---")
    arr_post, img_post = get_image(c, "Drone1", "0")
    img_post.save("/home/holetown/resource_aware_exploration/docs/status/logs/cold_registered_drone1.png")
    mean_post = arr_post.mean(axis=(0,1))
    std_post = arr_post.std(axis=(0,1))
    unique_post = len(np.unique(arr_post.reshape(-1, 3), axis=0))
    print(f"Post-registration shape: {arr_post.shape}")
    print(f"Post-registration RGB mean: {mean_post}")
    print(f"Post-registration RGB std:  {std_post}")
    print(f"Post-registration Unique colors: {unique_post}")

    # 6. Quantitative Delta Analysis
    diff = np.abs(arr_post.astype(float) - arr_baseline.astype(float))
    mse = np.mean((arr_post.astype(float) - arr_baseline.astype(float)) ** 2)
    max_diff = np.max(diff)
    mean_diff = np.mean(diff)
    changed_pixels = np.sum(np.any(diff > 5.0, axis=2))
    total_pixels = arr_post.shape[0] * arr_post.shape[1]
    pct_changed = (changed_pixels / total_pixels) * 100.0

    print("\n--- PHASE 4: QUANTITATIVE DELTA ANALYSIS ---")
    print(f"Mean Squared Error (MSE): {mse:.4f}")
    print(f"Mean Absolute Pixel Difference: {mean_diff:.4f}")
    print(f"Max Absolute Pixel Difference: {max_diff:.1f}")
    print(f"Pixels changed (>5 intensity delta): {changed_pixels}/{total_pixels} ({pct_changed:.2f}%)")
    print(f"Unique colors delta: {unique_post - unique_base:+d} ({unique_base} -> {unique_post})")

    # Save difference heatmap
    diff_norm = np.clip(diff * 5.0, 0, 255).astype(np.uint8) # amplify difference
    Image.fromarray(diff_norm).save("/home/holetown/resource_aware_exploration/docs/status/logs/cold_diff_amplified.png")
    print("Saved /home/holetown/resource_aware_exploration/docs/status/logs/cold_diff_amplified.png")

    # 7. Reset Drone1 pose back to spawn
    c.simSetVehiclePose(airsim.Pose(airsim.Vector3r(0.0, 0.0, 21.8), airsim.euler_to_quaternion(0.0, 0.0, 0.0)), True, "Drone1")
    print("\nDrone1 reset to spawn coordinates.")
    print("=== EXPERIMENT COMPLETE ===")

if __name__ == '__main__':
    main()

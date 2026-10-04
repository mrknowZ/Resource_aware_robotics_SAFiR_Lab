# Outdoor recording plan — j100_0751 (prepared only; the human drives)

Based on the live inspection 2026-10-04 and on bag 20260926T175216Z (see FIELD_REPORT.md). The existing data has 3 lanes on asphalt only, so the main goal is **new surfaces**.

## 0. Fixes before going out (human executes; config changes)
1. **Camera (D435, serial 138422074035, robot USB 3.2; no IMU).** First **tilt it down** (≈ 15–25°) so the ground ahead fills the image, then measure the height and pitch. Quickest option, the same way as 09-26: a manual launch on the robot in a second SSH terminal:
   ```bash
   ros2 launch realsense2_camera rs_launch.py camera_namespace:=j100_0751/sensors camera_name:=camera_0 \
     rgb_camera.color_profile:=640x480x30 depth_module.depth_profile:=640x480x15 pointcloud.enable:=false
   # camera pose for TF (measure x z pitch; + pitch = down in ROS convention):
   ros2 run tf2_ros static_transform_publisher --x 0.20 --y 0 --z 0.25 --roll 0 --pitch 0.35 --yaw 0 \
     --frame-id base_link --child-frame-id camera_0_link --ros-args -r __ns:=/j100_0751 -r /tf_static:=/j100_0751/tf_static
   ```
   Check that `.../color/image_raw/compressed` exists (`ros2 topic list | grep camera_0`). If it does not, `image_transport_plugins` is missing. The permanent fix is a `camera:` entry in `/etc/clearpath/robot.yaml`; verify the key names against the installed clearpath_config first.
2. **GPS**: `gps_0` (platform NMEA) is running; indoors it shows status −1, so check outside for status ≥ 0 before driving (`ros2 topic echo --once /j100_0751/sensors/gps_0/fix --field status`). Wait about 2–5 min outdoors for a fix. Optional: the GQ7 (`gps_1`) is configured but not on USB; connecting it would add RTK and a high-rate IMU (not required for this session).
3. **IMU TF**: set `publish_tf: false` for `imu_filter_madgwick`, so `imu_0_link` stays under `chassis_link` and is no longer re-parented to `odom`.
4. **Laptop disk**: only 9.3 GB is free. Record **on the robot** if its disk allows, or free space / use an external SSD.
5. **Clock**: the robot was 3.49 s behind the laptop on 10-04 and is unsynchronized (no internet, no chrony). Before each session set it from the laptop: `ssh administrator@192.168.131.1 "sudo date -u -s @$(date -u +%s.%N)"`. Better: install chrony on the robot with the laptop as server (a human decision). Re-measure afterwards; target < 50 ms.

## 1. Record command (on the robot; topic names verified live except camera_0, which is expected once launched)
```bash
N=/j100_0751
ros2 bag record -s mcap --max-bag-size 4000000000 -o ~/field_data/$(date -u +%Y%m%dT%H%M%SZ)_j100_0751_surfaces \
  $N/sensors/imu_0/data_raw $N/sensors/imu_0/data $N/sensors/imu_0/magnetic_field \
  $N/platform/odom $N/platform/odom/filtered $N/platform/joint_states $N/platform/dynamic_joint_states \
  $N/platform/motors/feedback $N/platform/motors/cmd_drive \
  $N/platform/mcu/status $N/platform/mcu/status/power $N/platform/bms/state \
  $N/platform/emergency_stop $N/platform/mcu/status/stop \
  $N/joy_teleop/cmd_vel $N/joy_teleop/joy $N/platform/cmd_vel_unstamped \
  $N/tf $N/tf_static /tf_static $N/robot_description /diagnostics $N/diagnostics \
  $N/sensors/gps_1/fix $N/sensors/gps_1/imu/data $N/sensors/gps_0/fix $N/sensors/gps_0/time_reference \
  $N/sensors/camera_0/color/image_raw/compressed $N/sensors/camera_0/color/camera_info \
  $N/sensors/camera_0/depth/image_rect_raw/compressedDepth $N/sensors/camera_0/depth/camera_info \
  $N/sensors/camera_0/extrinsics/depth_to_color \
  $N/sensors/lidar3d_0/velodyne_packets
```
Missing topics are fine: rosbag2 subscribes when they appear. **Do not record `color/image_raw`, `depth/image_rect_raw` or `lidar3d_0/points`.** On 09-26 those three made 137 GB in 46 min (≈ 3 GB/min).
- `velodyne_packets` can be converted back to points offline.
- Record on the **robot** (217 GB free). The laptop has only 9.3 GB free.

**Expected size (estimates, not measured):** proprioception + TF + power < 5 MB/min; color JPEG 640×480@30 ≈ 90 MB/min; compressedDepth @15 ≈ 130 MB/min; Velodyne packets ≈ 45 MB/min. **Total ≈ 0.3 GB/min, so ≈ 18 GB/h.** Raw images + `points` measured ≈ 3 GB/min on 09-26.

## 2. Pre-departure checks
- [ ] Battery V > 26 V (`platform/mcu/status/power` measured_voltages[0])
- [ ] Free disk ≥ 2× the planned minutes × 0.3 GB
- [ ] Live rates: IMU 50, odom 50, feedback 50, power 1, camera 30/15, GPS ≥ 1 with fix status ≥ 0
- [ ] Clock offset robot↔laptop < 50 ms
- [ ] **E-stop tested by the human** (press, then confirm the wheels do not respond to the joystick)
- [ ] Camera pitch measured with a phone inclinometer and written into robot.yaml

## 3. Driving protocol
- At start and end, record **2 min parked, motors idle** (idle-power baseline).
- One constant speed: **0.5 m/s** (matches the 09-26 asphalt lanes at 0.54 m/s, so they stay comparable), plus 2 passes per surface at 1.0 m/s. On 09-26 more than 99 % of the time was below 0.8 m/s. Hold the joystick steady; the turbo button gives 1.2 m/s.
- Straight passes **≥ 15 m**, no turning inside a strip. Turn outside it, then re-enter straight.
- Surfaces: asphalt (repeat of 09-26, as reference), gravel, grass, rough/broken ground, plus concrete/sidewalk if available. Lay cones at both ends of each 20–50 m strip, as on 09-26. **≥ 3 passes in each direction per surface.**
- Surface log for each pass: UTC time at start/end, surface name, pass direction, phone photo. A template is below.
- Drone (if used): nadir footage of the same strips at a fixed altitude (e.g. 20 m). Record the camera model, altitude and GPS/time; photograph a phone clock showing UTC at the start for time sync. Place GCP markers at the strip ends if possible.

| pass | UTC start | UTC end | surface | dir | speed | photo | notes |
|---|---|---|---|---|---|---|---|
| 1 | | | | → | 1.0 | | |

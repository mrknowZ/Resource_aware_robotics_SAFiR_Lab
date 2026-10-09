#!/bin/bash
# Session 3 recorder (Jackal j100_0751). Started by the field agent only when the operator says so.
# /tf is subscribed best-effort (session 2 lost /tf to a QoS mismatch).
source /etc/clearpath/setup.bash
N=/j100_0751; L=~/field_data/20261007_s3_logs
OUT=~/field_data/$(date -u +%Y%m%dT%H%M%SZ)_j100_0751_s3; echo $OUT > $L/current_bag.txt
exec ros2 bag record -s mcap --max-bag-size 4000000000 --qos-profile-overrides-path $L/qos_override.yaml -o $OUT \
  $N/sensors/imu_0/data_raw $N/sensors/imu_0/data $N/sensors/imu_0/magnetic_field \
  $N/platform/odom $N/platform/odom/filtered $N/platform/joint_states $N/platform/dynamic_joint_states \
  $N/platform/motors/feedback $N/platform/motors/cmd_drive \
  $N/platform/mcu/status $N/platform/mcu/status/power $N/platform/mcu/status/stop $N/platform/bms/state \
  $N/platform/emergency_stop $N/joy_teleop/cmd_vel $N/joy_teleop/joy $N/platform/cmd_vel_unstamped $N/cmd_vel \
  $N/tf $N/tf_static /tf_static $N/robot_description /diagnostics $N/diagnostics \
  $N/sensors/gps_0/fix $N/sensors/gps_0/time_reference $N/sensors/gps_0/nmea_sentence $N/sensors/gps_0/vel $N/sensors/gps_0/heading \
  $N/sensors/camera_0/color/image_raw/compressed $N/sensors/camera_0/color/camera_info \
  $N/sensors/camera_0/depth/image_rect_raw/compressedDepth $N/sensors/camera_0/depth/camera_info \
  $N/sensors/camera_0/extrinsics/depth_to_color \
  $N/sensors/lidar3d_0/velodyne_packets

#!/bin/bash
# Convert recorded VLP-16 packets (velodyne_msgs/VelodyneScan) of a session bag to point clouds with the OFFICIAL
# velodyne_pointcloud transform node + the VLP16 calibration (VLP16db.yaml), then save clouds in session-1 format
# (lidar_index.csv + lidar_npz/<t>.npz with xyz [m, sensor frame], intensity) for build_trajectory_labels.py.
# Offline; needs: ros-humble-velodyne-pointcloud, ros-humble-rosbag2-storage-mcap.
# Usage: convert_velodyne_packets.sh <bag_dir> <out_dir> [rate_hz=2] [t0 t1 ...]   (windows optional, robot-clock unix s)
set -euo pipefail
BAG=$1; OUT=$2; RATE=${3:-2}; shift 3 || true
set +u; source /opt/ros/humble/setup.bash; set -u
CAL=$(ros2 pkg prefix velodyne_pointcloud)/share/velodyne_pointcloud/params/VLP16db.yaml
[ -f "$CAL" ] || { echo "VLP16 calibration not found: $CAL"; exit 2; }
NS=/j100_0751/sensors/lidar3d_0
TMP=$(mktemp -d); mkdir -p "$OUT"
export ROS_DOMAIN_ID=${ROS_DOMAIN_ID_CONVERT:-77}   # isolated domain: never talks to a robot on the network
# transform node: packets -> points (calibration, model VLP16, fixed_frame '' = sensor frame)
ros2 run velodyne_pointcloud velodyne_transform_node --ros-args -r __ns:=$NS -r velodyne_packets:=$NS/velodyne_packets \
  -r velodyne_points:=$NS/points_converted -p calibration:="$CAL" -p model:=VLP16 \
  -p use_sim_time:=true > "$OUT/transform_node.log" 2>&1 &
TN=$!
sleep 3
ros2 bag record -s mcap -o "$TMP/points" $NS/points_converted --use-sim-time > "$OUT/record.log" 2>&1 &
RC=$!
sleep 3
ros2 bag play "$BAG" --topics $NS/velodyne_packets --clock 100 --rate ${PLAY_RATE:-1.0} > "$OUT/play.log" 2>&1
sleep 3; kill -INT $RC; sleep 3; kill -INT $TN || true; wait || true
python3 "$(dirname "$0")/extract_points_npz.py" "$TMP/points" "$OUT" "$RATE" "$@"
echo "points bag kept at $TMP/points (delete when done)"

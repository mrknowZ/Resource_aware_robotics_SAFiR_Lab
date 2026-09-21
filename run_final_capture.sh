#!/bin/bash

pkill -9 rviz2 || true
pkill -f hercules_ros_bridge.py || true

cd /home/holetown/resource_aware_exploration
./start_rviz.sh > rviz.log 2>&1 &
sleep 15

ros2 topic pub /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 1.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.1}}" > cmd_vel.log 2>&1 &
PUB_PID=$!

source /home/holetown/hercules_ws/herculesvenv/bin/activate
DIR_NAME="experiments/$(date +%Y%m%d_%H%M%S)_hercules_real_capture"

python3 scripts/capture_recorder.py --outdir "$DIR_NAME" --duration 90.0 > capture.log 2>&1

kill $PUB_PID
echo "Capture saved to $DIR_NAME"

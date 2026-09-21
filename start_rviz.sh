#!/bin/bash
set -e

echo "=== Sourcing ROS 2 Workspaces ==="
source /opt/ros/humble/setup.bash
source /home/holetown/hercules_ws/HERCULES/ros2/install/setup.bash
source /home/holetown/resource_aware_exploration/ros2_ws/install/setup.bash

echo "=== Launching ROS 2 Bridge and RViz2 ==="
ros2 launch resource_aware_bringup hercules_multi_robot.launch.py launch_rviz:=true husky_api_control:=true

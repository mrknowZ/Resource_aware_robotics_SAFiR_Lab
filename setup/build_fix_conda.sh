#!/bin/bash
set -e

# Strip Anaconda paths from the environment to prevent the libcurl conflict
export PATH=$(echo $PATH | tr ':' '\n' | grep -v "conda" | grep -v "miniconda" | grep -v "miniforge" | tr '\n' ':' | sed 's/:$//')
export LD_LIBRARY_PATH=$(echo $LD_LIBRARY_PATH | tr ':' '\n' | grep -v "conda" | grep -v "miniconda" | grep -v "miniforge" | tr '\n' ':' | sed 's/:$//')

echo "=== Cleaned Environment Variables ==="
echo "Building the ROS 2 workspace..."

cd /home/holetown/hercules_ws/HERCULES54/ros2

# Clean previous failed build
rm -rf build/hercules-ros2 install/hercules-ros2

source /opt/ros/humble/setup.bash
colcon build

if [ $? -eq 0 ]; then
    echo "================================================="
    echo "BUILD SUCCESSFUL! Now launching Unreal Engine..."
    echo "================================================="
    cd /home/holetown/resource_aware_exploration
    bash start_hercules.sh
else
    echo "Build failed."
fi

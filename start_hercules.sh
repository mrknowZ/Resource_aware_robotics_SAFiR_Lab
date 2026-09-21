#!/bin/bash
set -e

WORKSPACE="/home/holetown/hercules_ws"
UE_EDITOR="$WORKSPACE/UE_5.2/Engine/Binaries/Linux/UnrealEditor"
BLOCKS_PROJECT="$WORKSPACE/HERCULES/Unreal/Environments/Blocks/Blocks.uproject"
AIRSIM_DOCS="$HOME/Documents/AirSim"

echo "=== Configuring UAV + UGV Husky in settings.json ==="
mkdir -p "$AIRSIM_DOCS"
PROJECT_DIR="/home/holetown/resource_aware_exploration"
cp "$PROJECT_DIR/simulation/hercules/uav_husky/config/pilot_leader_follower.json" "$AIRSIM_DOCS/settings.json"
echo "Settings saved to $AIRSIM_DOCS/settings.json"

echo "=== Building ROS 2 Wrapper ==="
cd "$WORKSPACE/HERCULES/ros2"
source /opt/ros/humble/setup.bash
colcon build
echo "ROS 2 Wrapper built!"

echo "=== Launching Unreal Engine (Blocks Environment) ==="
echo "Unreal Editor will now open. When it loads, click the green 'Play' button in the toolbar to start the simulation."
echo "Keep this terminal open."
"$UE_EDITOR" "$BLOCKS_PROJECT" /Game/CityMapCalibrated

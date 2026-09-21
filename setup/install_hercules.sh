#!/bin/bash
set -e

echo "=== Gate H1: Preserving Gazebo Baseline ==="
cd /home/holetown/resource_aware_exploration
git add .
git commit -m "Freeze Gazebo baseline before transitioning to HERCULES" || echo "No changes to commit"
git tag -a gazebo_freeze_v1 -m "Final Gazebo baseline" || echo "Tag already exists"
echo "Baseline preserved."

echo "=== Gate H2: Creating Isolated HERCULES Workspace ==="
mkdir -p /home/holetown/hercules_ws
cd /home/holetown/hercules_ws
echo "Workspace created at /home/holetown/hercules_ws"

echo "=== Gate H3: Installing System Dependencies ==="
echo "Installing clang-12 and Vulkan drivers..."
sudo apt-get update
sudo apt-get install -y clang-12 libvulkan1 vulkan-tools curl git build-essential

echo "=== Cloning HERCULES Simulator ==="
if [ ! -d "HERCULES" ]; then
    git clone https://github.com/lunarlab-gatech/HERCULES.git
fi

echo "==========================================================="
echo "Dependencies installed and repository cloned."
echo "CRITICAL NEXT STEP: You must download Unreal Engine 5.2.1."
echo "Please follow the instructions provided by the AI to download it,"
echo "extract it to /home/holetown/hercules_ws/UE_5.2,"
echo "and then run the HERCULES build scripts."
echo "==========================================================="

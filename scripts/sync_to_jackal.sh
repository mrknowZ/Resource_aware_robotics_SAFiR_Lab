#!/usr/bin/env bash
# ==============================================================================
# Fast Sync Project to Clearpath Jackal Onboard Computer
# resource_aware_exploration project
# ==============================================================================
set -e

ROBOT_USER="${1:-administrator}"
ROBOT_IP="${2:-192.168.131.1}"
REMOTE_DEST="${3:-~/resource_aware_exploration}"

LOCAL_DIR="/home/holetown/resource_aware_exploration"

echo "========================================================="
echo "Syncing Project to Jackal Onboard Computer"
echo "Target: ${ROBOT_USER}@${ROBOT_IP}:${REMOTE_DEST}"
echo "========================================================="

# 1. Test ping
echo "Testing connection to ${ROBOT_IP}..."
if ! ping -c 1 -W 2 "${ROBOT_IP}" > /dev/null 2>&1; then
    echo "ERROR: Cannot reach ${ROBOT_IP}."
    echo "Please ensure:"
    echo "  1. Ethernet cable is plugged into Jackal service port."
    echo "  2. Your PC network interface is set to static IP (e.g., 192.168.131.100, netmask 255.255.255.0)."
    echo "  3. Or provide custom IP: ./sync_to_jackal.sh <user> <robot_ip>"
    exit 1
fi
echo "Connection OK!"

# 2. Sync files using rsync (excluding heavy simulation & build artifacts)
echo "Transferring project files (excluding heavy build & simulation assets)..."
rsync -avz --progress \
    --exclude '.git/lfs' \
    --exclude 'ros2_ws/build/' \
    --exclude 'ros2_ws/install/' \
    --exclude 'ros2_ws/log/' \
    --exclude 'rosbags/' \
    --exclude '__pycache__/' \
    --exclude '*.pyc' \
    --exclude '*.uasset' \
    --exclude '*.umap' \
    "${LOCAL_DIR}/" "${ROBOT_USER}@${ROBOT_IP}:${REMOTE_DEST}/"

echo ""
echo "========================================================="
echo "Files synced successfully!"
echo "Next, SSH into the Jackal and build the workspace:"
echo ""
echo "  ssh ${ROBOT_USER}@${ROBOT_IP}"
echo "  cd ${REMOTE_DEST}/ros2_ws"
echo "  source /opt/ros/humble/setup.bash"
echo "  colcon build --symlink-install"
echo "========================================================="

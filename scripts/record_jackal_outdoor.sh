#!/usr/bin/env bash
# ==============================================================================
# Jackal J100 Outdoor Sensor Recording Script
# resource_aware_exploration project
# ==============================================================================
set -e

SCENARIO="${1:-field_trial}"
OUTPUT_BASE="${2:-/home/holetown/resource_aware_exploration/rosbags}"

# Source ROS 2 environment
if [ -f "/opt/ros/humble/setup.bash" ]; then
    source /opt/ros/humble/setup.bash
fi

if [ -f "/home/holetown/clearpath/setup.bash" ]; then
    source /home/holetown/clearpath/setup.bash
fi

# Ensure storage directory exists
mkdir -p "${OUTPUT_BASE}"

# Check available disk space (require at least 5 GB)
AVAILABLE_KB=$(df "${OUTPUT_BASE}" | awk 'NR==2 {print $4}')
if [ "${AVAILABLE_KB}" -lt 5242880 ]; then
    echo "ERROR: Less than 5 GB available on storage volume (${AVAILABLE_KB} KB). Aborting."
    exit 1
fi

TIMESTAMP=$(date -u +%Y%m%dT%H%M%SZ)
BAG_NAME="${TIMESTAMP}_j100_outdoor_${SCENARIO}"
BAG_PATH="${OUTPUT_BASE}/${BAG_NAME}"

echo "========================================================="
echo "Jackal J100 Outdoor Sensor Data Collection"
echo "Scenario:   ${SCENARIO}"
echo "Bag Path:   ${BAG_PATH}"
echo "Start Time: $(date -u)"
echo "Free Disk:  $(( AVAILABLE_KB / 1024 / 1024 )) GB"
echo "========================================================="

# Determine available topics
ACTIVE_TOPICS=$(ros2 topic list 2>/dev/null || true)

# Topic candidates (namespaced and fallback non-namespaced)
WANTED_TOPICS=(
    # Velodyne 3D LiDAR
    "/j100_0000/sensors/lidar3d_0/points"
    "/j100_0000/sensors/lidar3d_0/scan"
    "/velodyne_points"
    "/scan"
    # Intel RealSense D435
    "/j100_0000/sensors/camera_0/color/image_raw"
    "/j100_0000/sensors/camera_0/color/image_raw/compressed"
    "/j100_0000/sensors/camera_0/color/camera_info"
    "/j100_0000/sensors/camera_0/depth/image_rect_raw"
    "/j100_0000/sensors/camera_0/depth/camera_info"
    "/camera/color/image_raw"
    "/camera/color/camera_info"
    "/camera/depth/image_rect_raw"
    "/camera/depth/camera_info"
    # Odometry & Kinematics
    "/j100_0000/platform/odom"
    "/j100_0000/platform/odom/filtered"
    "/odometry/filtered"
    "/odom"
    # IMU
    "/j100_0000/platform/imu/data"
    "/imu/data"
    "/imu/data_raw"
    # Battery & System Health (crucial for resource-aware exploration)
    "/j100_0000/platform/battery_state"
    "/j100_0000/platform/status"
    "/battery_state"
    # Commands & Velocity
    "/j100_0000/cmd_vel"
    "/j100_0000/platform/cmd_vel_unstamped"
    "/cmd_vel"
    # Transforms
    "/tf"
    "/tf_static"
)

RECORD_TOPICS=()
for t in "${WANTED_TOPICS[@]}"; do
    if echo "${ACTIVE_TOPICS}" | grep -q "^${t}$"; then
        RECORD_TOPICS+=("${t}")
    fi
done

if [ ${#RECORD_TOPICS[@]} -eq 0 ]; then
    echo "WARNING: None of the standard topics are currently detected."
    echo "Checking if ros2 topic list returned anything..."
    if [ -z "${ACTIVE_TOPICS}" ]; then
        echo "No ROS 2 topics found. Ensure the robot hardware nodes are running and ROS_DOMAIN_ID matches."
        echo "Active ROS_DOMAIN_ID: ${ROS_DOMAIN_ID:-0}"
        read -p "Do you want to record with pattern-based discovery (-a)? (y/n): " confirm
        if [ "$confirm" = "y" ] || [ "$confirm" = "Y" ]; then
            RECORD_CMD="ros2 bag record -a --max-cache-size 104857600 --max-bag-size 2147483648 -o ${BAG_PATH}"
        else
            exit 1
        fi
    else
        echo "Recording all active topics matching /j100_0000/..."
        RECORD_CMD="ros2 bag record -e '/j100_0000/.*|/tf.*' --max-cache-size 104857600 --max-bag-size 2147483648 -o ${BAG_PATH}"
    fi
else
    echo "Found ${#RECORD_TOPICS[@]} active topics to record:"
    for t in "${RECORD_TOPICS[@]}"; do
        echo "  - $t"
    done
    RECORD_CMD="ros2 bag record --max-cache-size 104857600 --max-bag-size 2147483648 -o ${BAG_PATH} ${RECORD_TOPICS[*]}"
fi

echo ""
echo "Starting ROS 2 bag recorder..."
echo "Press Ctrl+C to finish recording when done."
echo "Command: ${RECORD_CMD}"
echo ""

eval "${RECORD_CMD}"

echo ""
echo "========================================================="
echo "Recording complete!"
echo "Verifying bag integrity..."
if [ -d "${BAG_PATH}" ]; then
    ros2 bag info "${BAG_PATH}"
fi
echo "Data saved at: ${BAG_PATH}"
echo "========================================================="

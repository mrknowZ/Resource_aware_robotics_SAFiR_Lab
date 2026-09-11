#!/bin/bash
set -e

WORKSPACE="/home/holetown/hercules_ws"
PROJECT_DIR="/home/holetown/resource_aware_exploration"
UE_EDITOR="$WORKSPACE/UE_5.2/Engine/Binaries/Linux/UnrealEditor"
BLOCKS_PROJECT="$WORKSPACE/HERCULES/Unreal/Environments/Blocks/Blocks.uproject"
AIRSIM_DOCS="$HOME/Documents/AirSim"
SETTINGS_FILE="$AIRSIM_DOCS/settings.json"

export DISPLAY="${DISPLAY:-:1}"
if [ -z "$XAUTHORITY" ] && [ -f "/run/user/1000/gdm/Xauthority" ]; then
    export XAUTHORITY="/run/user/1000/gdm/Xauthority"
fi

configure_settings() {
    echo "=== [1/3] Ensuring UAV (Drone1) + UGV (Husky1) Hero Settings ==="
    mkdir -p "$AIRSIM_DOCS"
    cp "$PROJECT_DIR/simulation/hercules/uav_husky/config/pilot_leader_follower.json" "$SETTINGS_FILE"
    echo "AirSim settings verified at $SETTINGS_FILE"
}

run_unreal() {
    configure_settings
    echo "=== Launching Unreal Engine 5.2 (Blocks / CityMapCalibrated) ==="
    echo "When the editor window loads, press the green 'Play' button (or Alt+P) to begin simulation."
    # Project default (DefaultEngine.ini EditorStartupMap) is /Game/CityMap, whose
    # Cesium georeference height was a guess (200m) that spawns Husky1/Drone1
    # hundreds of metres underground per settings.json's flat-ground X/Y/Z. Load
    # /Game/CityMapCalibrated instead -- same map with the georeference height
    # corrected by ground-line-trace so ground z = 0 under Husky1's spawn point
    # (see simulation/hercules/cesium/calibrate_citymap_spawn.py).
    exec "$UE_EDITOR" "$BLOCKS_PROJECT" /Game/CityMapCalibrated
}

run_ros() {
    echo "=== Sourcing ROS 2 and Launching Multi-Robot Stack + RViz2 ==="
    source /opt/ros/humble/setup.bash
    source "$WORKSPACE/HERCULES/ros2/install/setup.bash"
    source "$PROJECT_DIR/ros2_ws/install/setup.bash"
    exec ros2 launch resource_aware_bringup hercules_multi_robot.launch.py launch_rviz:=true
}

run_teleop() {
    echo "=== Launching HERCULES Multi-Robot Teleoperation Console ==="
    source /opt/ros/humble/setup.bash
    source "$PROJECT_DIR/ros2_ws/install/setup.bash"
    exec python3 "$PROJECT_DIR/scripts/hercules_teleop.py"
}

run_all() {
    configure_settings
    echo "=== Launching Terminals via gnome-terminal ==="
    gnome-terminal --title="HERCULES 1: Unreal Engine" -- bash -c "$0 unreal; exec bash"
    sleep 2
    gnome-terminal --title="HERCULES 2: ROS 2 + RViz2" -- bash -c "sleep 5; $0 ros; exec bash"
    sleep 1
    gnome-terminal --title="HERCULES 3: Teleop Console" -- bash -c "sleep 7; $0 teleop; exec bash"
    echo "All tabs launched! Remember to click Play in the Unreal Editor window."
}

clean_processes() {
    echo "=== Cleaning up lingering simulation processes ==="
    pkill -9 -f "hercules_teleop.py" || true
    pkill -9 -f "hercules_ros_bridge" || true
    pkill -9 -f "rviz2" || true
    pkill -9 -f "octomap_server" || true
    pkill -9 -f "UnrealEditor" || true
    pkill -9 -f "ros2 launch" || true
    echo "Processes cleaned!"
}

MODE="${1:-all}"

case "$MODE" in
    clean)
        clean_processes
        ;;
    restart)
        clean_processes
        sleep 1
        run_all
        ;;
    unreal)
        run_unreal
        ;;
    ros)
        run_ros
        ;;
    teleop)
        run_teleop
        ;;
    all)
        run_all
        ;;
    *)
        echo "Usage: $0 [all|clean|restart|unreal|ros|teleop]"
        exit 1
        ;;
esac

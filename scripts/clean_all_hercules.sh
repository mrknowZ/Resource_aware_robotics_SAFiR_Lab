#!/usr/bin/env bash
set -euo pipefail

# Clean only the HERCULES Unreal/AirSim and project ROS processes.
# System ROS daemons, physical-robot nodes, and unrelated applications are untouched.
PATTERNS=(
  'UnrealEditor.*Blocks\.uproject'
  'resource_aware_bringup.*hercules_multi_robot'
  'ros2 launch resource_aware_bringup hercules_multi_robot'
  'hercules_ros_bridge\.py'
  'hercules_teleop\.py'
  'octomap_server_node.*hercules/lidar/octomap_in'
  'rviz2.*hercules_multi_robot\.rviz'
  'ros2 run rviz2.*hercules_multi_robot\.rviz'
  'map_to_world_ned'
  'husky1_to_base_link'
  'husky1_state_publisher'
  'husky1_joint_state_publisher'
)

collect_pids() {
  local pattern pid
  for pattern in "${PATTERNS[@]}"; do
    while read -r pid; do
      [[ -n "$pid" && "$pid" != "$$" ]] && printf '%s\n' "$pid"
    done < <(pgrep -f "$pattern" || true)
  done | sort -n -u
}

mapfile -t pids < <(collect_pids)
if ((${#pids[@]} == 0)); then
  echo "No HERCULES processes found."
  exit 0
fi

echo "Stopping HERCULES processes: ${pids[*]}"
kill -TERM "${pids[@]}" 2>/dev/null || true

alive=()
for pid in "${pids[@]}"; do
  kill -0 "$pid" 2>/dev/null && alive+=("$pid")
done
if ((${#alive[@]} > 0)); then
  echo "Force-stopping remaining HERCULES processes: ${alive[*]}"
  kill -KILL "${alive[@]}" 2>/dev/null || true
fi

echo "HERCULES Unreal/AirSim/ROS cleanup complete."

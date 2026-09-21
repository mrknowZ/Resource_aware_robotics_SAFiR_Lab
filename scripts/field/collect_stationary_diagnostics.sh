#!/usr/bin/env bash
# Read-only field diagnostics. Does not change ROS parameters/services or command motion.
set -u
set -o pipefail

if [[ $# -lt 1 || $# -gt 2 ]]; then
  echo "Usage: bash $0 NEW_OUTPUT_DIRECTORY [NAMESPACE]" >&2
  exit 2
fi
output=$1
namespace=${2:-/j100_0751}
if [[ ! $namespace =~ ^/[A-Za-z0-9_]+$ ]]; then
  echo 'Namespace must be a single /robot_identifier.' >&2
  exit 2
fi
if ! command -v ros2 >/dev/null; then
  echo 'Source the existing compatible ROS environment first; no environment changes were made.' >&2
  exit 2
fi
if ! mkdir -- "$output"; then
  echo 'Output directory must be new; nothing overwritten.' >&2
  exit 2
fi
capture() {
  local label=$1
  shift
  printf '%q ' "$@" >> "$output/commands.txt"
  printf '\n' >> "$output/commands.txt"
  timeout --signal=INT --kill-after=2s 8s "$@" > "$output/$label.txt" 2>&1
  local status=$?
  printf '%s exit=%s\n' "$label" "$status" >> "$output/status.txt"
  return 0
}
{
  date --utc --iso-8601=seconds
  hostname
  printf 'ROS_DISTRO=%s\nROS_DOMAIN_ID=%s\nRMW_IMPLEMENTATION=%s\nROS_LOCALHOST_ONLY=%s\n' \
    "${ROS_DISTRO:-unset}" "${ROS_DOMAIN_ID:-unset}" "${RMW_IMPLEMENTATION:-unset}" "${ROS_LOCALHOST_ONLY:-unset}"
} > "$output/environment.txt"
capture clock timedatectl show -p NTPSynchronized -p NTP -p Timezone
capture chrony_tracking chronyc tracking
capture chrony_sources chronyc sources -v
capture nodes ros2 node list
capture topics ros2 topic list -t
capture tf_publishers ros2 topic info "$namespace/tf" --verbose
capture static_tf_publishers ros2 topic info "$namespace/tf_static" --verbose
capture imu_publishers ros2 topic info "$namespace/sensors/imu_0/data" --verbose
capture scan_publishers ros2 topic info "$namespace/sensors/lidar3d_0/scan" --verbose
capture odom_publishers ros2 topic info "$namespace/platform/odom" --verbose
capture imu_sample ros2 topic echo "$namespace/sensors/imu_0/data" --once
capture odom_to_lidar ros2 run tf2_ros tf2_echo odom lidar3d_0_laser \
  --ros-args -r /tf:="$namespace/tf" -r /tf_static:="$namespace/tf_static" -p use_sim_time:=false
# Only query a bounded set of relevant nodes; never dump arbitrary parameters/secrets.
count=0
while IFS= read -r node; do
  [[ $node =~ ^/[A-Za-z0-9_/]+$ ]] || continue
  [[ $node == *imu* || $node == *rviz* || $node == *lidar* ]] || continue
  (( count += 1 ))
  (( count <= 6 )) || break
  label=${node//\//_}
  capture "${label}_info" ros2 node info "$node"
  capture "${label}_parameter_names" ros2 param list "$node"
  capture "${label}_sim_time" ros2 param get "$node" use_sim_time
  if [[ $node == *imu* ]]; then
    capture "${label}_publish_tf" ros2 param get "$node" publish_tf
    capture "${label}_fixed_frame" ros2 param get "$node" fixed_frame
    capture "${label}_reverse_tf" ros2 param get "$node" reverse_tf
  fi
done < "$output/nodes.txt"
echo "Read-only reports saved in $output. Timeouts/missing commands are recorded, not hidden."
echo 'Review reports before sharing. No recording, parameter changes, robot services or motion commands were used.'

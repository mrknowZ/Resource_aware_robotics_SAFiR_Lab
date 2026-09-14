#!/usr/bin/env bash
set -eo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUTPUT_BASE="${1:-${PROJECT_DIR}/rosbags}"
DURATION_SECONDS="${DURATION_SECONDS:-30}"

source /opt/ros/humble/setup.bash
set -u
export ROS_DOMAIN_ID="${ROS_DOMAIN_ID:-0}"
export ROS_LOCALHOST_ONLY="${ROS_LOCALHOST_ONLY:-0}"
export RMW_IMPLEMENTATION="${RMW_IMPLEMENTATION:-rmw_fastrtps_cpp}"

mkdir -p "${OUTPUT_BASE}"
available_kb="$(df -P "${OUTPUT_BASE}" | awk 'NR == 2 {print $4}')"
if [[ -z "${available_kb}" || "${available_kb}" -lt 5242880 ]]; then
    echo "ERROR: at least 5 GiB free is required at ${OUTPUT_BASE}" >&2
    exit 1
fi

topics=(
    /j100_0751/sensors/lidar3d_0/scan
    /j100_0751/sensors/imu_0/data
    /j100_0751/platform/odom
    /j100_0751/sensors/gps_0/fix
    /j100_0751/platform/bms/state
    /j100_0751/tf
    /j100_0751/tf_static
)
live_topics=""
for attempt in {1..10}; do
    live_topics="$(ros2 topic list --no-daemon)"
    missing=0
    for topic in "${topics[@]}"; do
        grep -Fxq "${topic}" <<<"${live_topics}" || missing=1
    done
    [[ "${missing}" -eq 0 ]] && break
    sleep 1
done
for topic in "${topics[@]}"; do
    grep -Fxq "${topic}" <<<"${live_topics}" || {
        echo "ERROR: required topic is not currently advertised: ${topic}" >&2
        exit 1
    }
done

timestamp="$(date -u +%Y%m%dT%H%M%SZ)"
bag_path="${OUTPUT_BASE}/${timestamp}_j100_0751_stationary"
qos_file="$(mktemp)"
trap 'rm -f "${qos_file}"' EXIT
cat >"${qos_file}" <<'EOF'
/j100_0751/sensors/lidar3d_0/scan:
  history: keep_last
  depth: 10
  reliability: reliable
  durability: volatile
/j100_0751/sensors/imu_0/data:
  history: keep_last
  depth: 20
  reliability: reliable
  durability: volatile
/j100_0751/platform/odom:
  history: keep_last
  depth: 20
  reliability: reliable
  durability: transient_local
/j100_0751/sensors/gps_0/fix:
  history: keep_last
  depth: 10
  reliability: reliable
  durability: volatile
/j100_0751/platform/bms/state:
  history: keep_last
  depth: 10
  reliability: best_effort
  durability: volatile
/j100_0751/platform/mcu/status/power:
  history: keep_last
  depth: 10
  reliability: best_effort
  durability: volatile
/j100_0751/diagnostics:
  history: keep_last
  depth: 10
  reliability: reliable
  durability: volatile
/j100_0751/tf:
  history: keep_last
  depth: 100
  reliability: reliable
  durability: volatile
/j100_0751/tf_static:
  history: keep_last
  depth: 1
  reliability: reliable
  durability: transient_local
EOF

echo "Recording ${DURATION_SECONDS}s to ${bag_path}"
timeout --signal=INT --kill-after=60s "${DURATION_SECONDS}s" \
ros2 bag record \
    --max-bag-size 1073741824 \
    --qos-profile-overrides-path "${qos_file}" \
    -o "${bag_path}" \
    "${topics[@]}"
record_status=$?
if [[ "${record_status}" -ne 0 && "${record_status}" -ne 124 ]]; then
    exit "${record_status}"
fi
ros2 bag info "${bag_path}"

#!/usr/bin/env bash
# Passive field recording only. Source the field laptop's ROS environment first.
# Positional arguments: SCENARIO OUTPUT_BASE; remaining flags pass through.
set -euo pipefail
ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
if [[ ${1:-} == --help || ${1:-} == -h ]]; then
    exec python3 "$ROOT/scripts/field/record_outdoor.py" record --help
fi
SCENARIO=${1:-field_trial}
OUTPUT_BASE=${2:-"$ROOT/rosbags"}
if (( $# > 0 )); then shift; fi
if (( $# > 0 )); then shift; fi
exec python3 "$ROOT/scripts/field/record_outdoor.py" record \
    --scenario "$SCENARIO" --output-base "$OUTPUT_BASE" "$@"

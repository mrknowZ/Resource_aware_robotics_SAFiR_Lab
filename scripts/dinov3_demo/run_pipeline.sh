#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
PYTHON="${PYTHON:-$ROOT/.venv-terrain/bin/python}"
IMAGE="${1:-$ROOT/experiments/dinov3_uav_demo/input/uav_rgb.png}"
OUTPUT="${2:-$ROOT/experiments/dinov3_uav_demo/results}"

if [[ ! -x "$PYTHON" ]]; then
  echo "Missing Python environment: $PYTHON" >&2
  exit 2
fi
if [[ ! -f "$IMAGE" ]]; then
  echo "Missing UAV image: $IMAGE" >&2
  exit 2
fi
if [[ -e "$OUTPUT" ]]; then
  echo "Output exists; choose a new output path to preserve results: $OUTPUT" >&2
  exit 2
fi

exec env -u PYTHONPATH "$PYTHON" "$ROOT/scripts/dinov3_demo/extract_features.py" \
  --image "$IMAGE" --output "$OUTPUT" --device cuda --clusters 6
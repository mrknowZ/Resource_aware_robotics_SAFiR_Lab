#!/usr/bin/env bash
# One-frame passive capture and offline CPU inference; no simulation/control changes.
set -e
cd "$(dirname "${BASH_SOURCE[0]}")/../.."
source /opt/ros/humble/setup.bash
if [ ! -f experiments/aerial_demo/input/uav_rgb.png ]; then
    /usr/bin/python3 scripts/aerial_demo/capture_rgb.py --timeout 60
fi
env -u PYTHONPATH XFORMERS_DISABLED=1 OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 \
    .venv-terrain/bin/python scripts/aerial_demo/represent.py \
    --repo "$HOME/.cache/aerial_demo/dinov2" \
    --weights "$HOME/.cache/aerial_demo/dinov2_vits14_pretrain.pth"

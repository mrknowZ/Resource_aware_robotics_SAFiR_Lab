#!/bin/bash

# Activate the AirSim Python environment
source /home/holetown/hercules_ws/herculesvenv/bin/activate

# Move to the project root
cd /home/holetown/resource_aware_exploration

# Generate a unique directory name with the current timestamp
DIR_NAME="experiments/$(date +%Y%m%d_%H%M%S)_hercules_bounded_capture_pilot"

echo "=========================================================="
echo "Starting capture recorder!"
echo "Saving to: $DIR_NAME"
echo "=========================================================="

# Run the python script
python3 scripts/capture_recorder.py --outdir "$DIR_NAME" --duration 90.0

echo "=========================================================="
echo "Capture finished! Saved to $DIR_NAME"
echo "Please tell Antigravity this folder name so it can process it!"
echo "=========================================================="

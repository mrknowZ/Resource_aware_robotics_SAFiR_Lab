#!/bin/bash
# Multi-objective choice (Mz, Momega, motor energy) on the three clips; needs maps_clip.npz from run_planner.sh. CPU, seconds.
set -e
cd "$(dirname "$0")/../.."
for c in A_asphalt_to_gravel B_gravel_packed_to_loose C_asphalt_area; do
  .venv-terrain/bin/python scripts/field/multiobjective_drone_routes.py --maps results/20261012_multiobjective_routes/$c/maps_clip.npz \
    --actual-path experiments/20261012_s3_clips_for_planning/$c/clip_actual.json --out results/20261012_multiobjective_routes/choice
done

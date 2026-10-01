#!/usr/bin/env bash
# Step 1 of docs/plans/TRAJECTORY_OUTCOME_PLAN_2026-10-01.md: outcome labels from existing simulator captures.
# Offline (no simulator connection). Run from the repository root.
set -euo pipefail
PY=/home/holetown/hercules_ws/herculesvenv/bin/python
OUT=results/20261001_outcome_labels_existing
$PY scripts/trajectory_outcomes.py experiments/20261001_*_bev_tt_run*_capture experiments/20261001_*_bev_tth_run*_capture \
    --out $OUT/bev --summary
$PY scripts/trajectory_outcomes.py experiments/20260930_*_cmf_*_capture --out $OUT/drive_test --summary
/usr/bin/python3 $OUT/by_direction.py
/usr/bin/python3 $OUT/breakdown.py > /dev/null
/home/holetown/resource_aware_exploration/.venv-terrain/bin/python $OUT/make_figures.py

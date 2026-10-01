#!/bin/bash
# Drives 2-6 of the cost-map drive test (simulation). Each run places the Husky at the path start (Rig.place)
# and follows the path (drive_straight_capture.py --waypoints). Alternating paths so drift over time hits both.
cd /home/holetown/resource_aware_exploration
PLAN=results/20260930_costmap_drive_test/plan_dinov2_s0/drive_plan.json
LAY=results/20260930_costmap_drive_test/track_rebuild2
run() {  # $1 run number, $2 path name
  echo "=== drive $1 ($2) $(date -u +%H:%M:%S)"
  timeout 400 /home/holetown/hercules_ws/herculesvenv/bin/python scripts/tt_capture_run.py --run $1 \
    --waypoints $PLAN --path-name $2 --tag-prefix cm_$2 --layout-dir $LAY 2>&1 \
    | grep -E "PLACE|placed|Husky at|reached|DONE|RESULT|FAIL|STUCK|stuck|coarse_rock_|fine_gravel_|smooth_|CAPTURE_DIR|Traceback|Error"
  echo "rc=${PIPESTATUS[0]}"
}
run 2 planned; run 3 straight; run 4 planned; run 5 straight; run 6 planned

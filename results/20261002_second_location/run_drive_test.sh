#!/bin/bash
# Step 7 (R2): drive test on Track C -- straight vs planned path (plan_dinov2_s0), alternating, the same controller as
# the Region A drive test (results/20260930_costmap_drive_test/final.sh: pure pursuit, steer kp 3.0, look-ahead 3 m,
# 0.9 m/s, drone 20 m). SIMULATION ONLY. Retry once only if nothing was driven. Log: run_drive_test.log
cd /home/holetown/resource_aware_exploration
HPY=/home/holetown/hercules_ws/herculesvenv/bin/python
D=results/20261002_second_location
PLAN=$D/plan_dinov2_s0/drive_plan.json
drive() {  # $1 run, $2 path
  for attempt in 1 2; do
    echo "=== run $1 ($2) attempt $attempt $(date -u +%H:%M:%S)"
    out=$(timeout 400 $HPY scripts/tt_capture_run.py --run $1 --waypoints $PLAN --path-name $2 --tag-prefix cmc_$2 \
          --layout-dir $D/track_C --steer-kp 3.0 --lookahead 3.0 2>&1)
    echo "$out" | grep -E "PLACE FAILED|CAPTURE FAILED|reached|RESULT|STUCK|strips crossed|CAPTURE_DIR|Traceback|Error" | sort -u
    echo "$out" | grep -q "CAPTURE_DIR" && return
  done
}
drive 1 straight; drive 2 planned; drive 3 straight; drive 4 planned; drive 5 straight; drive 6 planned
echo "=== ALL DONE $(date -u +%H:%M:%S)"

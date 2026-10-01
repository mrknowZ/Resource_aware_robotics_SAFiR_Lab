#!/bin/bash
# Final drive set: straight and planned (2.5 m margin plan) alternating, identical controller (steer kp 3.0, look-ahead 3 m).
cd /home/holetown/resource_aware_exploration
HPY=/home/holetown/hercules_ws/herculesvenv/bin/python
PLAN=results/20260930_costmap_drive_test/plan_dinov2_s0_inflate2p5/drive_plan.json
LAY=results/20260930_costmap_drive_test/track_rebuild2
drive() {  # $1 run, $2 path
  echo "=== final run $1 ($2) $(date -u +%H:%M:%S)"
  timeout 150 $HPY -c "import sys; sys.path.insert(0,'scripts'); import run_route_session as r; g=r.Rig(20.0,4.0); print('PLACE', g.place(11.625, 9.125, 0.0, print) or 'ok')" 2>&1 | grep -E "PLACE"
  [ "$2" = planned ] && timeout 120 tools/rae husky turn 90 2>&1 | grep -E "now heading|FAIL|rae:"
  timeout 300 $HPY scripts/tt_capture_run.py --run $1 --waypoints $PLAN --path-name $2 --tag-prefix cmf_$2 --layout-dir $LAY \
    --no-place --steer-kp 3.0 --lookahead 3.0 2>&1 | grep -E "reached|RESULT|STUCK|strips crossed|CAPTURE_DIR|Traceback|Error" | sort -u
}
[ -n "$RUNS" ] && { eval "$RUNS"; echo "=== ALL DONE $(date -u +%H:%M:%S)"; exit; }
drive 1 straight; drive 2 planned; drive 3 straight; drive 4 planned; drive 5 straight; drive 6 planned
echo "=== ALL DONE $(date -u +%H:%M:%S)"

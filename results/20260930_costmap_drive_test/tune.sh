#!/bin/bash
# One tuning drive of the planned path (2.5 m margin plan): $1 run number, $2 steer kp, $3 lookahead (m).
cd /home/holetown/resource_aware_exploration
HPY=/home/holetown/hercules_ws/herculesvenv/bin/python
echo "=== tune run $1 kp=$2 lookahead=$3 $(date -u +%H:%M:%S)"
timeout 150 $HPY -c "import sys; sys.path.insert(0,'scripts'); import run_route_session as r; g=r.Rig(20.0,4.0); print('PLACE', g.place(11.625, 9.125, 0.0, print) or 'ok')" 2>&1 | grep -E "PLACE"
timeout 120 tools/rae husky turn 90 2>&1 | grep -E "now heading|FAIL|rae:"
timeout 300 $HPY scripts/tt_capture_run.py --run $1 --waypoints results/20260930_costmap_drive_test/plan_dinov2_s0_inflate2p5/drive_plan.json \
  --path-name planned --tag-prefix cm_tune --layout-dir results/20260930_costmap_drive_test/track_rebuild2 --no-place \
  --steer-kp $2 --lookahead $3 2>&1 | grep -E "reached|DONE|RESULT|STUCK|ground/reported|strips crossed|CAPTURE_DIR|Traceback|Error"

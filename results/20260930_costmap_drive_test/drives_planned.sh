#!/bin/bash
# Planned drives 4 and 6: place at heading 0 (Rig.place fails at heading 90, WORKLOG step 14), turn to 90, drive.
cd /home/holetown/resource_aware_exploration
HPY=/home/holetown/hercules_ws/herculesvenv/bin/python
for r in 4 6; do
  echo "=== drive $r (planned) $(date -u +%H:%M:%S)"
  timeout 150 $HPY -c "import sys; sys.path.insert(0,'scripts'); import run_route_session as r; g=r.Rig(20.0,4.0); print('PLACE', g.place(11.625, 9.125, 0.0, print) or 'ok')" 2>&1 | grep -E "PLACE|placed"
  timeout 120 tools/rae husky turn 90 2>&1 | grep -E "now heading|OK|FAIL|rae:"
  timeout 300 $HPY scripts/tt_capture_run.py --run $r --waypoints results/20260930_costmap_drive_test/plan_dinov2_s0/drive_plan.json \
    --path-name planned --tag-prefix cm_planned --layout-dir results/20260930_costmap_drive_test/track_rebuild2 --no-place 2>&1 \
    | grep -E "reached|DONE|RESULT|STUCK|ground/reported|strips crossed|CAPTURE_DIR|Traceback|Error|FAILED"
  echo "rc=${PIPESTATUS[0]}"
done

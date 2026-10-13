#!/bin/bash
# Two more traversability-path drives (runs 3 and 4) after run 2 of run_drive_test.sh; same settings. SIMULATION ONLY.
cd /home/holetown/resource_aware_exploration
HPY=/home/holetown/hercules_ws/herculesvenv/bin/python; O=results/20261013_sim_traversability_path
for r in 3 4; do
  for attempt in 1 2; do
    echo "=== run $r (trav) attempt $attempt $(date -u +%H:%M:%S)"
    out=$(timeout 500 $HPY scripts/tt_capture_run.py --run $r --waypoints $O/plan_traversability/drive_plan.json --path-name planned \
          --tag-prefix trv_trav --layout-dir $O/field_E_rebuild --steer-kp 3.0 --lookahead 3.0 2>&1)
    echo "$out" | grep -E "PLACE FAILED|CAPTURE FAILED|reached|RESULT|STUCK|strips crossed|CAPTURE_DIR|Traceback|Error" | sort -u
    echo "$out" | grep -q "CAPTURE_DIR" && break
  done
done
echo "=== ALL DONE $(date -u +%H:%M:%S)"

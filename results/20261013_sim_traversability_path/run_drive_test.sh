#!/bin/bash
# Drive test of the traversability path on field E: (baseline, traversability) x 3, alternating. Same controller as the
# E4 drive test (results/20261002_paper_completion/e4_fig5/run_drive_test.sh). SIMULATION ONLY. Retry once only if
# nothing was driven. Log: run_drive_test.log
cd /home/holetown/resource_aware_exploration
HPY=/home/holetown/hercules_ws/herculesvenv/bin/python
E=results/20261002_paper_completion/e4_fig5; O=results/20261013_sim_traversability_path
drive() {  # $1 run, $2 plan dir, $3 path name, $4 tag
  for attempt in 1 2; do
    echo "=== run $1 ($4) attempt $attempt $(date -u +%H:%M:%S)"
    out=$(timeout 500 $HPY scripts/tt_capture_run.py --run $1 --waypoints $2/drive_plan.json --path-name $3 \
          --tag-prefix trv_$4 --layout-dir $O/field_E_rebuild --steer-kp 3.0 --lookahead 3.0 2>&1)
    echo "$out" | grep -E "PLACE FAILED|CAPTURE FAILED|reached|RESULT|STUCK|strips crossed|CAPTURE_DIR|Traceback|Error" | sort -u
    echo "$out" | grep -q "CAPTURE_DIR" && return
  done
}
r=1
for rep in 1 2 3; do
  drive $r $E/plan_Mz shortest base; r=$((r+1))
  drive $r $O/plan_traversability planned trav; r=$((r+1))
done
echo "=== ALL DONE $(date -u +%H:%M:%S)"

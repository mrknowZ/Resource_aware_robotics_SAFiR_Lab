#!/bin/bash
# E4 (paper Fig. 5) drive test on field E: baseline (shortest feasible) and one path per metric (Mz, Momega, Mp_sim),
# 3 drives each, alternating (B, Mz, Mo, Mp) x 3. Same controller as Region A / C / D drive tests (pure pursuit, steer
# kp 3.0, look-ahead 3 m, 0.9 m/s, drone 20 m). SIMULATION ONLY. Retry once only if nothing was driven.
# GPU_HOLD must exist (training paused). Log: run_drive_test.log
cd /home/holetown/resource_aware_exploration
HPY=/home/holetown/hercules_ws/herculesvenv/bin/python
E=results/20261002_paper_completion/e4_fig5
drive() {  # $1 run, $2 plan metric, $3 path name in that plan, $4 tag
  for attempt in 1 2; do
    echo "=== run $1 ($4) attempt $attempt $(date -u +%H:%M:%S)"
    out=$(timeout 500 $HPY scripts/tt_capture_run.py --run $1 --waypoints $E/plan_$2/drive_plan.json --path-name $3 \
          --tag-prefix e4_$4 --layout-dir $E/field_E --steer-kp 3.0 --lookahead 3.0 2>&1)
    echo "$out" | grep -E "PLACE FAILED|CAPTURE FAILED|reached|RESULT|STUCK|strips crossed|CAPTURE_DIR|Traceback|Error" | sort -u
    echo "$out" | grep -q "CAPTURE_DIR" && return
  done
}
r=1
for rep in 1 2 3; do
  drive $r Mz shortest base; r=$((r+1))
  drive $r Mz planned Mz; r=$((r+1))
  drive $r Momega planned Momega; r=$((r+1))
  drive $r Mp_sim planned Mpsim; r=$((r+1))
done
echo "=== ALL DONE $(date -u +%H:%M:%S)"

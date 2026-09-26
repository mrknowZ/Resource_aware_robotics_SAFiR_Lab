#!/bin/bash
# SIMULATION ONLY: positive-control capture series on the v3 test track (workstream S, 2026-09-26).
# One run at a time; each run: scripts/tt_capture_run.py (place -> rae capture 20 m AGL -> route.json -> rae check).
cd /home/holetown/resource_aware_exploration
PY=/home/holetown/hercules_ws/herculesvenv/bin/python
LOG=experiments/20260926_tt_session/session_log.txt
PLAN="2:7:south 3:10:north 4:9:south 5:6:north 6:11:south 7:5:north 8:10:south 9:11:north 10:8:south 11:7:north 12:6:south 13:9:north 14:5:south"
for item in ${1:-$PLAN}; do
  IFS=: read r e d <<< "$item"
  echo "=== $(date +%T) run $r lane E$e $d" | tee -a $LOG
  timeout 420 $PY -u scripts/tt_capture_run.py --run $r --lane-e $e --direction $d 2>&1 | grep -v "^Connected\|Client Ver\|^$" > experiments/20260926_tt_session/run$(printf %02d $r).log
  rc=$?
  grep -E "RESULT|fine_gravel_|smooth_|coarse_rock_|CAPTURE_DIR|FAILED|STUCK|stuck|placed" experiments/20260926_tt_session/run$(printf %02d $r).log | tee -a $LOG
  echo "=== $(date +%T) run $r done (pipe rc $rc)" | tee -a $LOG
done
echo "SERIES DONE $(date +%T)" | tee -a $LOG

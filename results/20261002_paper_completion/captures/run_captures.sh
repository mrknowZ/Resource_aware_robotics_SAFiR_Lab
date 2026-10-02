#!/usr/bin/env bash
# W1 (paper completion plan, SIMULATION ONLY): straight-lane captures with drone 20 m + Husky front camera 2 Hz
# + Husky1/control.txt at test-track locations D, C, A. Same protocol as the earlier truth drives
# (tt_capture_run defaults: 0.9 m/s PI, --throttle-ki 0.3, no brake, drone 20 m). Retry a run once only if nothing
# was driven (no CAPTURE_DIR). Usage: run_captures.sh D|C|A [first_run_index] ; run detached from anywhere.
set -u
cd "$(dirname "$0")/../../.."
PY=/home/holetown/hercules_ws/herculesvenv/bin/python
LOC=$1; FIRST=${2:-1}
case $LOC in
  D) P=pcD_run; L=results/20261002_third_location/track_D; AX=--lane-n
     SPECS=("-286 east" "-288 west" "-290 east" "-292 west" "-294 east" "-287 west" "-291 east" "-293 west");;
  C) P=pcC_run; L=results/20261002_paper_completion/captures/track_C_rebuild; AX=--lane-n
     SPECS=("-81 east" "-83 west" "-85 east" "-87 west" "-89 east" "-82 west" "-86 east" "-88 west");;
  A) P=pcA_run; L=results/20261002_paper_completion/captures/track_A_rebuild; AX=--lane-e
     SPECS=("5 north" "6 south" "7 north" "8 south" "9 north" "10 south" "11 north" "8 north");;
  *) echo "unknown location $LOC"; exit 2;;
esac
for ((i=FIRST; i<=${#SPECS[@]}; i++)); do
  set -- ${SPECS[$((i-1))]}
  for attempt in 1 2; do
    # 2026-10-02: other agents' GPU training slows rendering and so the IMU (D runs 6-8 failed at 28/s; 0.8/s parked
    # at 07:29 UTC). Before each drive, wait (no limit) until the parked genuine IMU rate is >= 55/s (uncontended 82.6/s; D runs 1-5 drove at 70-79/s).
    w=0
    until r=$($PY results/20261002_paper_completion/captures/imu_rate_probe.py 55 2>&1); do
      [ $((w % 10)) -eq 0 ] && echo "    $(date -u +%T) waiting for render rate: $(echo "$r" | tail -1) | GPU: $(nvidia-smi --query-compute-apps=pid --format=csv,noheader | tr '\n' ' ')"
      w=$((w+1)); sleep 30
    done
    echo "    $(date -u +%T) $(echo "$r" | tail -1)"
    echo "=== $(date -u +%T) ${P}0$i $AX $1 $2 (attempt $attempt)"
    out=$($PY scripts/tt_capture_run.py --run $i --tag-prefix $P --layout-dir $L $AX="$1" --direction "$2" --front-hz 2 2>&1)
    echo "$out" | grep -E "PLACE FAILED|CAPTURE FAILED|CAPTURE_DIR|RESULT|STUCK|strips crossed|ground/reported|Mz|Traceback|Error" | tail -14
    echo "$out" | grep -q "CAPTURE_DIR" && break
    echo "--- no CAPTURE_DIR; last output lines:"; echo "$out" | tail -8
  done
done
echo "=== $(date -u +%T) done $LOC"

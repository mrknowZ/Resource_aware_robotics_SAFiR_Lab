#!/usr/bin/env bash
# Step 3: ground-truth drives across Track D (SIMULATION ONLY). Same protocol as the Region A held-out runs
# (results/20260926_test_track_heldout/captures.md: tt_capture_run defaults = 0.9 m/s PI, --throttle-ki 0.3, no brake,
# drone 20 m). Lanes alternate east/west. Run detached from the repository root; log run_truth.log.
set -u
cd "$(dirname "$0")/../.."
PY=/home/holetown/hercules_ws/herculesvenv/bin/python
L=results/20261002_third_location/track_D
i=0
for spec in "-286 east" "-288 west" "-290 east" "-292 west" "-294 east" "-287 west" "-291 east" "-293 west"; do
  set -- $spec; i=$((i+1))
  for attempt in 1 2; do
    echo "=== $(date -u +%T) ttd_run0$i lane N $1 $2 (attempt $attempt)"
    out=$($PY scripts/tt_capture_run.py --run $i --tag-prefix ttd_run --layout-dir $L --lane-n "$1" --direction "$2" 2>&1)
    echo "$out" | grep -E "PLACE FAILED|CAPTURE FAILED|CAPTURE_DIR|RESULT|STUCK|strips crossed|ground/reported|Mz" | tail -12
    # retry once only if nothing was driven (no capture folder), as in Step 3 of the outcome plan
    echo "$out" | grep -q "CAPTURE_DIR" && break
  done
done
echo "=== $(date -u +%T) done"

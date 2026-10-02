#!/usr/bin/env bash
# Replacement runs for pcD_run06-08, which failed the IMU gate because GPU training ran during them (WORKLOG,
# main-session decision ~07:45 UTC). Same lanes and protocol; new run numbers 09-11; the failed originals stay recorded.
# Rebuilds Track D from its original ground grid first and refuses to drive unless the objects are identical.
set -u
cd "$(dirname "$0")/../../.."
PY=/home/holetown/hercules_ws/herculesvenv/bin/python
L=results/20261002_paper_completion/captures/track_D_rebuild
$PY scripts/build_test_track.py --spec results/20261002_third_location/track_D_spec.json --seed 3 --out $L \
    --ground-cache results/20261002_third_location/track_D/ground_grid_collision.npz 2>&1 | grep -E "total spawned|rror"
$PY - <<'PY' || { echo "TRACK D REBUILD NOT IDENTICAL: no drives"; exit 2; }
import json, sys
a = json.load(open("results/20261002_third_location/track_D/layout_objects.json"))["objects"]
b = json.load(open("results/20261002_paper_completion/captures/track_D_rebuild/layout_objects.json"))["objects"]
print("Track D rebuild identical to the record:", a == b); sys.exit(0 if a == b else 1)
PY
i=8
for spec in "-287 west" "-291 east" "-293 west"; do
  set -- $spec; i=$((i+1))
  for attempt in 1 2; do
    until r=$($PY results/20261002_paper_completion/captures/imu_rate_probe.py 55 2>&1); do sleep 30; done
    echo "    $(date -u +%T) $(echo "$r" | tail -1)"
    echo "=== $(date -u +%T) pcD_run$(printf %02d $i) N $1 $2 (attempt $attempt)"
    out=$($PY scripts/tt_capture_run.py --run $i --tag-prefix pcD_run --layout-dir $L --lane-n "$1" --direction "$2" --front-hz 2 2>&1)
    echo "$out" | grep -E "PLACE FAILED|CAPTURE FAILED|CAPTURE_DIR|RESULT|STUCK|ground/reported|Traceback|Error" | tail -8
    echo "$out" | grep -q "CAPTURE_DIR" && break
  done
done
echo "=== $(date -u +%T) done"

#!/usr/bin/env bash
# E5 (SIMULATION ONLY): W1's straight-lane captures (results/20261002_paper_completion/captures/run_captures.sh) repeated
# with the SOFTWARE GIMBAL (--gimbal) — same tracks (rebuilt from their records, objects checked identical), same lanes,
# directions, drone 20 m, front camera 2 Hz, 0.9 m/s PI. Retry a run once only if nothing was driven (no CAPTURE_DIR).
# Usage: run_captures.sh D|C|A [first_run_index]. GPU_HOLD must exist (no training while recording).
set -u
cd "$(dirname "$0")/../.."
PY=/home/holetown/hercules_ws/herculesvenv/bin/python
G=results/20261003_gimbal_experiment
LOC=$1; FIRST=${2:-1}
case $LOC in
  D) P=pgD_run; REC=results/20261002_third_location/track_D/layout_objects.json; AX=--lane-n
     BUILD="--spec results/20261002_third_location/track_D_spec.json --seed 3 --ground-cache results/20261002_third_location/track_D/ground_grid_collision.npz"
     SPECS=("-286 east" "-288 west" "-290 east" "-292 west" "-294 east" "-287 west" "-291 east" "-293 west");;
  C) P=pgC_run; REC=results/20261002_second_location/track_C/layout_objects.json; AX=--lane-n
     BUILD="--spec results/20261002_second_location/track_C_spec.json --seed 2 --ground-cache results/20261002_second_location/track_C/ground_grid_collision.npz"
     SPECS=("-81 east" "-83 west" "-85 east" "-87 west" "-89 east" "-82 west" "-86 east" "-88 west");;
  A) P=pgA_run; REC=results/20260926_test_track/layout_objects.json; AX=--lane-e
     BUILD="--seed 0 --ground-cache results/20260926_test_track/ground_grid_collision.npz"
     SPECS=("5 north" "6 south" "7 north" "8 south" "9 north" "10 south" "11 north" "8 north");;
  *) echo "unknown location $LOC"; exit 2;;
esac
L=$G/track_$LOC
if [ "$FIRST" = 1 ]; then
  echo "=== $(date -u +%T) rebuild track $LOC: $BUILD"
  $PY scripts/build_test_track.py $BUILD --out $L > $L.build.txt 2>&1 || { echo "BUILD FAILED"; tail -5 $L.build.txt; exit 3; }
  $PY - "$L/layout_objects.json" "$REC" <<'PYEOF' || exit 4
import json, sys
a, b = (json.load(open(p)) for p in sys.argv[1:3])
same = a.get('objects') == b.get('objects')
print(f"track objects identical to the record: {same} ({len(a.get('objects', []))} objects)")
sys.exit(0 if same else 1)
PYEOF
fi
for ((i=FIRST; i<=${#SPECS[@]}; i++)); do
  set -- ${SPECS[$((i-1))]}
  for attempt in 1 2; do
    w=0
    until r=$($PY results/20261002_paper_completion/captures/imu_rate_probe.py 45 2>&1); do
      [ $((w % 10)) -eq 0 ] && echo "    $(date -u +%T) waiting for render rate: $(echo "$r" | tail -1)"
      w=$((w+1)); sleep 30
    done
    echo "    $(date -u +%T) $(echo "$r" | tail -1)"
    echo "=== $(date -u +%T) ${P}0$i $AX $1 $2 (attempt $attempt)"
    out=$($PY scripts/tt_capture_run.py --run $i --tag-prefix $P --layout-dir $L $AX="$1" --direction "$2" --front-hz 2 --gimbal 2>&1)
    echo "$out" | grep -E "PLACE FAILED|CAPTURE FAILED|CAPTURE_DIR|RESULT|STUCK|strips crossed|Traceback|Error" | tail -10
    echo "$out" | grep -q "CAPTURE_DIR" && break
    echo "--- no CAPTURE_DIR; last output lines:"; echo "$out" | tail -8
  done
done
echo "=== $(date -u +%T) done $LOC"

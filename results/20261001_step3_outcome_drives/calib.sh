#!/usr/bin/env bash
# Step 3, WORKLOG Step 10: low-speed calibration with the brake off and a throttle floor (SIMULATION ONLY).
# Run from the repository root. Log: calib.log
set -u
cd "$(dirname "$0")/../.."
PY=/home/holetown/hercules_ws/herculesvenv/bin/python
D=results/20261001_step3_outcome_drives
T=$D/track_seed0_20261002
echo "=== $(date -u +%FT%TZ) build seed-0 track -> $T"
$PY scripts/build_test_track.py --seed 0 --out "$T" --ground-cache results/20260926_test_track/ground_grid_collision.npz 2>&1 | grep -E "total spawned|ERROR|Error" || true
$PY - "$T" <<'PY' || { echo "VERIFY FAILED: track differs from the 2026-09-26 record; no drives"; exit 2; }
import json, sys
a = json.load(open("results/20260926_test_track/layout_objects.json"))["objects"]
b = json.load(open(sys.argv[1] + "/layout_objects.json"))["objects"]
print("track identical to the 2026-09-26 record:", a == b, len(b), "objects"); sys.exit(0 if a == b else 1)
PY
for spec in "1 0.5" "2 0.7"; do
  set -- $spec
  echo "=== $(date -u +%FT%TZ) calibration drive s3_cal0$1: lane E 8 south, speed $2, brake off, floor 0.02"
  $PY scripts/tt_capture_run.py --run "$1" --speed "$2" --tag-prefix s3_cal --layout-dir "$T" \
      --front-hz 2 --lidar-hz 10 --brake-kp 0 --min-throttle 0.02 --stuck-s 5 --lane-e 8 --direction south 2>&1 \
      | grep -E "CAPTURE_DIR|RESULT|STUCK|PLACE|gate|speed|running:" | tail -12
done
echo "=== $(date -u +%FT%TZ) done"

#!/usr/bin/env bash
# Supervisor I/O readings on Brushify Lake_Showcase (2026-10-14). SIMULATION ONLY: moves only the simulated Husky.
# Usage: bash results/20261014_sim_readings/lake/drive_set.sh [--go] [NAME_FILTER]
#   dry run by default; NAME_FILTER is a regex on drive names (e.g. 'lk_L1_v070_r1' for the pilot drive).
# Each drive: tt_capture_run.py places the Husky on the lane start (teleport), follows the lane's waypoints
# (pure pursuit) at the target speed, logs IMU/pose/LiDAR 10 Hz/drone images. Resources are logged for the set.
source /home/holetown/resource_aware_exploration/results/20261003_power_model/validation/common.sh
[ $GO -eq 1 ] && shift
FILTER=${1:-.}
D=results/20261014_sim_readings/lake
SPEC=$D/specs.json
LAY=$D/layout
PLAN=$LAY/drive_plan.json
preflight
[ -f "$LAY/layout.json" ] && [ -f "$PLAN" ] || die "run build_surface_map.py layout first"
OUT=$D/runs/$(date -u +%Y%m%d_%H%M%S)
[ $GO -eq 1 ] && mkdir -p "$OUT" || OUT=$D/runs/DRYRUN
MAN=$OUT/manifest.jsonl
say "output folder: $OUT (manifest: $MAN)"
if [ $GO -eq 1 ]; then
    /usr/bin/python3 scripts/resource_logger.py --out "$OUT/resources.csv" > "$OUT/resource_logger.log" 2>&1 &
    RLOG=$!; trap 'kill -INT $RLOG 2>/dev/null; wait $RLOG 2>/dev/null' EXIT
    say "resource logger PID $RLOG -> $OUT/resources.csv"
else echo "  [dry] /usr/bin/python3 scripts/resource_logger.py --out $OUT/resources.csv &"; fi
while IFS=$'\t' read -r name lane area speed rep; do
    run_tt "$name" "\"study\": \"sim_readings_lake_20261014\", \"lane\": \"$lane\", \"area\": \"$area\", \"repeat\": $rep, \"v_ref_nominal\": $speed, \"lidar_hz\": 10" \
        --run 1 --layout-dir "$LAY" --waypoints "$PLAN" --path-name "$lane" --speed "$speed" \
        --steer-kp 3.0 --lookahead 3.0 --smooth-brake --stuck-s 5 --lidar-hz 10
done < <(python3 - "$SPEC" "$FILTER" <<'PYEOF'
import json, re, sys
for d in json.load(open(sys.argv[1]))["drives"]:
    if re.search(sys.argv[2], d["name"]):
        print(f"{d['name']}\t{d['lane']}\t{d['area']}\t{d['v_ref']}\t{d['repeat']}")
PYEOF
)
say "done: $MAN; restart the drone follower after the set (scripts/run_australia_simulation.sh follow)"

#!/usr/bin/env bash
# Step 6 planner trade-off drives (PREREGISTRATION.md). SIMULATION ONLY; never a physical robot.
#   drive_set.sh        dry run (prints commands, touches no simulator)
#   drive_set.sh --go   drives the SIMULATED Husky (only when no other script drives the simulator)
# Uses the capture helpers of the power-validation wrappers (preflight, render-rate wait, retry, manifest).
source /home/holetown/resource_aware_exploration/results/20261003_power_model/validation/common.sh
D=results/20261006_step6_planner_drives
WP=$D/drive_paths.json
L=results/20261006_step6_planner_drives/track_seed1
COMMON=(--stuck-s 5 --lidar-hz 10 --speed 0.9 --brake-kp 0 --min-throttle 0.02 --lookahead ${LOOKAHEAD:-1.5} --steer-kp 3.0)

start_out() { OUT=$D/runs/$(date -u +%Y%m%d_%H%M%S)_$1; if [ $GO -eq 1 ]; then mkdir -p "$OUT"; else OUT=$D/runs/DRYRUN_$1; fi
              MAN=$OUT/manifest.jsonl; say "output folder: $OUT"; }

preflight
[ -f "$WP" ] || die "run python3 $D/make_paths.py first"
start_out step6_la${LOOKAHEAD:-1.5}
ORDER=(fast balanced vibration_safe vibration_close)
k=0
for round in 0 1 2; do
    for i in 0 1 2 3; do
        name=${ORDER[$(( (i + round) % 4 ))]}; k=$((k+1))
        run_tt "s6_${name}_" "\"study\": \"step6_planner\", \"round\": $((round+1)), \"path\": \"$name\", \"layout\": \"seed1\", \"lidar_hz\": 10" \
            --run $k --layout-dir "$L" --waypoints "$WP" --path-name "$name" "${COMMON[@]}"
    done
done
say "done. Manifest: $MAN. Restart the drone follower (project rule)."

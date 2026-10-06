#!/usr/bin/env bash
# Power validation, T7 only (SIMULATION ONLY): the two frame-rate drives of session 2, re-run after the wrapper
# deadlock of 2026-10-06 (the 45/s render wait cannot pass at t.MaxFPS 40). Track D is still spawned from
# results/20261003_power_model/validation/runs/20261006_071248_s2_track_D (objects identical to the record). Same lanes, throttle and logging as session2_track.sh's T7 block.
# Usage:  session2_T7.sh  (dry run)   |   session2_T7.sh --go
source "$(dirname "$0")/common.sh"
preflight
LOC=D; L=results/20261003_power_model/validation/runs/20261006_071248_s2_track_D/track_D
LANES=("-286 east" "-288 west")
start_out s2_track_D_T7
say "## T7 frame rate: lanes 1-2 again at fixed $PRIMARY with t.MaxFPS 40, then restore"
console "t.MaxFPS 40"
RENDER_MIN=35
for i in 1 2; do
    set -- ${LANES[$((i-1))]}; n=$1; d=$2
    run_tt pv_tD_fps40_ "\"test\": \"terrain\", \"track\": \"D\", \"lane\": $n, \"direction\": \"$d\", \"controller\": \"fixed\", \"fixed_throttle\": $PRIMARY, \"fps_cap\": 40" \
        --run "$i" --layout-dir "$L" --lane-n="$n" --direction "$d" --speed 0.85 --fixed-throttle $PRIMARY
done
unset RENDER_MIN
console "t.MaxFPS 0"
say "done. Manifest: $MAN. Restart the drone follower afterwards (project rule)."

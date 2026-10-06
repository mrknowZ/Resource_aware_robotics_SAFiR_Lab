#!/usr/bin/env bash
# Power validation, extra SESSION (SIMULATION ONLY): T1 replication site B (6.8 deg) at the primary throttle, x3.
# Replaces C1, which stalls at 0.15 (VALIDATION_PLAN.md amendment 2026-10-06 07:15 UTC). Same wrapper and logging.
# Usage:  session_slopeB.sh  (dry run)   |   session_slopeB.sh --go
source "$(dirname "$0")/common.sh"
preflight
start_out s1b_slopeB
LA=(--lookahead 1.5 --steer-kp 3.0)
say "## T1 slope, replication site B: uphill at the primary throttle x3"
for k in 1 2 3; do
    run_tt pv_slope_B_up_ "\"test\": \"slope\", \"site\": \"B\", \"direction\": \"up\", \"controller\": \"fixed\", \"fixed_throttle\": $PRIMARY" \
        --run $k --waypoints $PLANS/slope_paths.json --path-name up_B --layout-dir $BARE --speed 0.85 \
        --fixed-throttle $PRIMARY "${LA[@]}"
done
say "done. Manifest: $MAN. Next: restart the drone follower; run_analysis.sh with this manifest added."

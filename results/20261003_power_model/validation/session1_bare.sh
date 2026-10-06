#!/usr/bin/env bash
# Power validation, SESSION 1 (SIMULATION ONLY): bare ground, no spawned props. Fresh simulator (`rae sim start`),
# drone lifted (`rae drone up --agl 20`), route-B parameter read done (VALIDATION_PLAN.md section 6).
#   T0 parked; T1 uphill slopes C2/C1/C4 at the primary throttle (+ C2 at 0.6, + C4 braked downhill);
#   T2/flat D0 at primary/0.3/0.6 and PI;
#   T5 circles R3/R6 cw/ccw.  29 drives, ~45 min of simulator time.
# Usage:  session1_bare.sh            dry run: prints every command
#         session1_bare.sh --go       drives the SIMULATED Husky (only when no other agent drives the simulator)
# Afterwards restart the drone follower (project rule) and run run_analysis.sh on the manifest.
source "$(dirname "$0")/common.sh"
preflight
start_out s1_bare
LA=(--lookahead 1.5 --steer-kp 3.0)

say "## T0 parked (30 s, throttle 0, at the spawn)"
if [ $GO -eq 1 ]; then
    hd=$("$PY" scripts/sim_status.py --json | "$PY" -c 'import json,sys; print(json.load(sys.stdin)["sim"]["husky"]["heading_deg"])')
    out=$(tools/rae capture --heading "$hd" --distance 1 --agl 20 --tag pv_parked01 -- --fixed-throttle 0 --duration 30 --log-wheel-energy 2>&1)
    echo "$out" >> "$OUT/session.log"
    cap=$(echo "$out" | sed -n 's/^.*Output folder: \(experiments\/[^ ]*_capture\).*$/\1/p' | tail -1)
    [ -n "$cap" ] && convert "$cap"
    [ -n "$cap" ] && echo "{\"capture\": \"$cap\", \"test\": \"parked\", \"site\": \"spawn\", \"controller\": \"fixed\", \"fixed_throttle\": 0.0, \"domain\": \"sim\"}" >> "$MAN"
else
    echo "  [dry] tools/rae capture --heading <current> --distance 1 --agl 20 --tag pv_parked01 -- --fixed-throttle 0 --duration 30 --log-wheel-energy"
fi

say "## T1 slope: uphill at the primary throttle (C2 x3, C1 x3, C4 x2), C2 at ${HIGH[1]} x2, C4 braked downhill x2"
k=0
for site in C2 C2 C2 C1 C1 C1 C4 C4; do
    k=$((k+1))
    run_tt pv_slope_${site}_up_ "\"test\": \"slope\", \"site\": \"$site\", \"direction\": \"up\", \"controller\": \"fixed\", \"fixed_throttle\": $PRIMARY" \
        --run $k --waypoints $PLANS/slope_paths.json --path-name up_$site --layout-dir $BARE --speed 0.85 \
        --fixed-throttle $PRIMARY "${LA[@]}"
done
for k in 1 2; do
    run_tt pv_slope_C2_up_hi_ "\"test\": \"slope\", \"site\": \"C2\", \"direction\": \"up\", \"controller\": \"fixed\", \"fixed_throttle\": ${HIGH[1]}" \
        --run $k --waypoints $PLANS/slope_paths.json --path-name up_C2 --layout-dir $BARE --speed 0.85 --fixed-throttle ${HIGH[1]} "${LA[@]}"
done
for k in 1 2; do   # braked downhill: PI 0.6 m/s with the negative-throttle brake; analysed only if brake work is logged
    run_tt pv_slope_C4_down_ "\"test\": \"slope\", \"site\": \"C4\", \"direction\": \"down\", \"controller\": \"brake\"" \
        --run $k --waypoints $PLANS/slope_paths.json --path-name down_C4 --layout-dir $BARE --speed 0.6 --brake-kp 1.0 "${LA[@]}"
done

say "## T2 / flat references on bare Track D ground: fixed $PRIMARY / ${HIGH[*]} east+west, PI east+west"
k=0
for thr in $PRIMARY "${HIGH[@]}"; do
    for p in east_N286 west_N290; do
        k=$((k+1)); d=${p%%_*}
        run_tt pv_flat_ "\"test\": \"flat\", \"site\": \"D0\", \"direction\": \"$d\", \"controller\": \"fixed\", \"fixed_throttle\": $thr" \
            --run $k --waypoints $PLANS/flat_D0.json --path-name $p --layout-dir $BARE --speed 0.85 --fixed-throttle $thr "${LA[@]}"
    done
done
for p in east_N290 west_N286; do
    k=$((k+1)); d=${p%%_*}
    run_tt pv_flat_ "\"test\": \"flat\", \"site\": \"D0\", \"direction\": \"$d\", \"controller\": \"pi\"" \
        --run $k --waypoints $PLANS/flat_D0.json --path-name $p --layout-dir $BARE --speed 0.9 --min-throttle 0.02 "${LA[@]}"
done

say "## T5 turning: circles R3 / R6, cw / ccw, x2, fixed primary throttle (expect NO extra wheel energy)"
k=0
for rep in 1 2; do
    for p in R3_cw R3_ccw R6_cw R6_ccw; do
        k=$((k+1)); R=${p%%_*}; R=${R#R}; d=${p##*_}
        run_tt pv_turn_ "\"test\": \"turn\", \"site\": \"D0\", \"direction\": \"$d\", \"radius_m\": $R, \"controller\": \"fixed\", \"fixed_throttle\": $PRIMARY" \
            --run $k --waypoints $PLANS/turns_D0.json --path-name $p --layout-dir $BARE --speed 0.85 --fixed-throttle $PRIMARY "${LA[@]}"
    done
done
say "done. Manifest: $MAN. Next: restart the drone follower; session2_track.sh D; session2_track.sh C; run_analysis.sh."

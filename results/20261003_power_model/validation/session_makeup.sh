#!/usr/bin/env bash
# Power validation MAKE-UP drives (SIMULATION ONLY): the 7 re-run drives lost to the logger-startup bug (fixed in
# 4144a3f). Same conditions as the originals: same lanes, throttle, sites, FPS cap, logging. Order follows what is
# spawned: Track C lanes (C still spawned) -> clear -> bare D0 circles -> rebuild D -> D lanes -> T7 lane at 40 fps.
# Usage:  session_makeup.sh (dry run) | session_makeup.sh --go
source "$(dirname "$0")/common.sh"
preflight
start_out s_makeup
LA=(--lookahead 1.5 --steer-kp 3.0)
LC=$V/runs/20261006_094806_s2_track_C/track_C
say "## Track C (still spawned from $LC): lanes -87 west, -82 west at $PRIMARY"
for x in "4 -87 west" "6 -82 west"; do set -- $x
    run_tt pv_tC_fxP_mk_ "\"test\": \"terrain\", \"track\": \"C\", \"lane\": $2, \"direction\": \"$3\", \"controller\": \"fixed\", \"fixed_throttle\": $PRIMARY" \
        --run $1 --layout-dir $LC --lane-n=$2 --direction $3 --speed 0.85 --fixed-throttle $PRIMARY
done
say "## clear the track objects (bare ground for the D0 circles)"
if [ $GO -eq 1 ]; then "$PY" scripts/build_test_track.py --destroy-only > "$OUT/destroy.txt" 2>&1; else echo "  [dry] build_test_track.py --destroy-only"; fi
say "## T5 circles R6 cw x2 on bare D0 at $PRIMARY"
for k in 3 7; do
    run_tt pv_turn_mk_ "\"test\": \"turn\", \"site\": \"D0\", \"direction\": \"cw\", \"radius_m\": 6, \"controller\": \"fixed\", \"fixed_throttle\": $PRIMARY" \
        --run $k --waypoints $PLANS/turns_D0.json --path-name R6_cw --layout-dir $BARE --speed 0.85 --fixed-throttle $PRIMARY "${LA[@]}"
done
LD=$OUT/track_D
say "## rebuild Track D -> $LD"
if [ $GO -eq 1 ]; then
    "$PY" scripts/build_test_track.py --spec results/20261002_third_location/track_D_spec.json --seed 3 \
        --ground-cache results/20261002_third_location/track_D/ground_grid_collision.npz --out "$LD" > "$LD.build.txt" 2>&1 || die "BUILD FAILED"
    "$PY" - "$LD/layout_objects.json" results/20261002_third_location/track_D/layout_objects.json <<'PYEOF' || die "rebuilt objects differ"
import json, sys
a, b = (json.load(open(p)) for p in sys.argv[1:3]); same = a.get('objects') == b.get('objects')
print(f"track objects identical to the record: {same} ({len(a.get('objects', []))} objects)"); sys.exit(0 if same else 1)
PYEOF
else echo "  [dry] build Track D, compare objects"; fi
say "## Track D lanes -288 west, -290 east at $PRIMARY"
for x in "2 -288 west" "3 -290 east"; do set -- $x
    run_tt pv_tD_fxP_mk_ "\"test\": \"terrain\", \"track\": \"D\", \"lane\": $2, \"direction\": \"$3\", \"controller\": \"fixed\", \"fixed_throttle\": $PRIMARY" \
        --run $1 --layout-dir $LD --lane-n=$2 --direction $3 --speed 0.85 --fixed-throttle $PRIMARY
done
say "## T7: lane -288 west at $PRIMARY with t.MaxFPS 40"
console "t.MaxFPS 40"; RENDER_MIN=35
run_tt pv_tD_fps40_mk_ "\"test\": \"terrain\", \"track\": \"D\", \"lane\": -288, \"direction\": \"west\", \"controller\": \"fixed\", \"fixed_throttle\": $PRIMARY, \"fps_cap\": 40" \
    --run 2 --layout-dir $LD --lane-n=-288 --direction west --speed 0.85 --fixed-throttle $PRIMARY
unset RENDER_MIN; console "t.MaxFPS 0"
say "done. Manifest: $MAN. Restart the drone follower afterwards (project rule)."

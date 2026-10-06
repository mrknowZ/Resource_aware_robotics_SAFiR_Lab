#!/usr/bin/env bash
# Power validation, SESSION 2 (D) / 3 (C) (SIMULATION ONLY): rebuild the test track from its record (objects must be
# identical), then drive its lanes.
#   D: T3 + T4 at the primary fixed throttle (6 lanes), 0.3 (4), 0.6 (4); PI (4, diagnostic); T7 two lanes again
#      with t.MaxFPS 40.
#      20 drives, ~28 min.
#   C: replication of T3 at the primary fixed throttle (6 lanes). ~14 min incl. rebuild.
# Usage: session2_track.sh D|C [--go]   (dry run without --go). One driver of the simulator at a time.
LOC=${1:-}; shift || true
source "$(dirname "$0")/common.sh"
preflight
case $LOC in
  D) REC=results/20261002_third_location/track_D/layout_objects.json
     BUILD="--spec results/20261002_third_location/track_D_spec.json --seed 3 --ground-cache results/20261002_third_location/track_D/ground_grid_collision.npz"
     LANES=("-286 east" "-288 west" "-290 east" "-292 west" "-294 east" "-287 west");;
  C) REC=results/20261002_second_location/track_C/layout_objects.json
     BUILD="--spec results/20261002_second_location/track_C_spec.json --seed 2 --ground-cache results/20261002_second_location/track_C/ground_grid_collision.npz"
     LANES=("-81 east" "-83 west" "-85 east" "-87 west" "-89 east" "-82 west");;
  *) die "usage: session2_track.sh D|C [--go]";;
esac
start_out s2_track_$LOC
L=$OUT/track_$LOC

say "## rebuild track $LOC: build_test_track.py $BUILD --out $L"
if [ $GO -eq 1 ]; then
    "$PY" scripts/build_test_track.py --destroy-only > "$OUT/destroy.txt" 2>&1
    "$PY" scripts/build_test_track.py $BUILD --out "$L" > "$L.build.txt" 2>&1 || die "BUILD FAILED (see $L.build.txt)"
    "$PY" - "$L/layout_objects.json" "$REC" <<'PYEOF' || die "rebuilt objects differ from the record"
import json, sys
a, b = (json.load(open(p)) for p in sys.argv[1:3])
same = a.get('objects') == b.get('objects')
print(f"track objects identical to the record: {same} ({len(a.get('objects', []))} objects)")
sys.exit(0 if same else 1)
PYEOF
else
    echo "  [dry] $PY scripts/build_test_track.py --destroy-only; $PY scripts/build_test_track.py $BUILD --out $L; compare objects with $REC"
fi

lane() {  # lane TAG FIELDS INDEX extra-args
    local tag=$1 fields=$2 i=$3; shift 3
    set -- ${LANES[$((i-1))]} "$@"
    local n=$1 d=$2; shift 2
    run_tt "$tag" "\"test\": \"terrain\", \"track\": \"$LOC\", \"lane\": $n, \"direction\": \"$d\", $fields" \
        --run "$i" --layout-dir "$L" --lane-n="$n" --direction "$d" --speed 0.85 "$@"
}

if [ "$LOC" = D ]; then
    say "## T3/T4a primary: fixed $PRIMARY, 6 lanes"
    for i in 1 2 3 4 5 6; do lane pv_tD_fxP_ "\"controller\": \"fixed\", \"fixed_throttle\": $PRIMARY" $i --fixed-throttle $PRIMARY; done
    say "## T4a: fixed ${HIGH[*]}, 4 lanes each"
    for h in "${HIGH[@]}"; do
        for i in 1 2 3 4; do lane pv_tD_fx${h#0.}_ "\"controller\": \"fixed\", \"fixed_throttle\": $h" $i --fixed-throttle $h; done
    done
    say "## T4b diagnostic: the PI capture protocol (0.9 m/s, ki 0.3, floor 0.02), 4 lanes"
    for i in 1 2 3 4; do lane pv_tD_pi_ "\"controller\": \"pi\"" $i --min-throttle 0.02; done
    say "## T7 frame rate: lanes 1-2 again at fixed $PRIMARY with t.MaxFPS 40, then restore"
    console "t.MaxFPS 40"
    RENDER_MIN=35   # the IMU rate is capped near 40/s at 40 fps; the default 45/s wait never ends (deadlock 2026-10-06)
    for i in 1 2; do lane pv_tD_fps40_ "\"controller\": \"fixed\", \"fixed_throttle\": $PRIMARY, \"fps_cap\": 40" $i --fixed-throttle $PRIMARY; done
    console "t.MaxFPS 0"
    unset RENDER_MIN
else
    say "## T3 replication at Track C: fixed $PRIMARY, 6 lanes"
    for i in 1 2 3 4 5 6; do lane pv_tC_fxP_ "\"controller\": \"fixed\", \"fixed_throttle\": $PRIMARY" $i --fixed-throttle $PRIMARY; done
fi
say "done. Manifest: $MAN. Restart the drone follower afterwards (project rule)."

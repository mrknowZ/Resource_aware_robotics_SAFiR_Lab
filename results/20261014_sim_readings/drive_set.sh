#!/usr/bin/env bash
# Supervisor I/O readings in simulation (2026-10-14). SIMULATION ONLY: moves only the simulated Husky.
# Usage:  bash results/20261014_sim_readings/drive_set.sh [--go] LOCATION [NAME_FILTER]
#   LOCATION     seed4 | C   (each run rebuilds that location's test track; building one removes the other)
#   NAME_FILTER  optional regex on drive names, e.g. 'sr_seed4_l1_v050_r1' for the pilot drive
# Dry run by default (prints every command). Reuses the power-validation helpers (preflight, run_tt, GPU_HOLD,
# one-driver check, render-rate wait) and logs CPU/GPU/RAM/temperature with scripts/resource_logger.py.
source /home/holetown/resource_aware_exploration/results/20261003_power_model/validation/common.sh
[ $GO -eq 1 ] && shift
LOC=${1:?location: seed4 or C}
FILTER=${2:-.}
D=results/20261014_sim_readings
SPEC=$D/specs.json
LAY=$D/track_$LOC

preflight
read -r SEED ORDER SPECFILE GCACHE SRC < <(python3 - "$SPEC" "$LOC" <<'PYEOF'
import json, sys
L = json.load(open(sys.argv[1]))["locations"][sys.argv[2]]
print(L["seed"], L["order"] or "-", L["spec"] or "-", L["ground_cache"], L["layout_src"])
PYEOF
) || die "unknown location $LOC"

OUT=$D/runs/$(date -u +%Y%m%d_%H%M%S)_$LOC
[ $GO -eq 1 ] && mkdir -p "$OUT" || OUT=$D/runs/DRYRUN_$LOC
MAN=$OUT/manifest.jsonl
say "output folder: $OUT (manifest: $MAN)"

# 1. rebuild the track for this location from its saved spec/seed, then check it matches the earlier layout
build=("$PY" scripts/build_test_track.py --seed "$SEED" --out "$LAY" --ground-cache "$GCACHE")
[ "$SPECFILE" != "-" ] && build+=(--spec "$SPECFILE")
[ "$ORDER" != "-" ] && build+=(--order "$ORDER")
if [ $GO -eq 0 ]; then echo "  [dry] ${build[*]}"
else
    say "building track $LOC: ${build[*]}"
    "${build[@]}" > "$OUT/build_track.log" 2>&1 || die "track build failed (see $OUT/build_track.log)"
    python3 - "$LAY/layout_objects.json" "$SRC/layout_objects.json" <<'PYEOF' || die "rebuilt layout differs from $SRC"
import json, sys
a, b = (json.load(open(p))["objects"] for p in sys.argv[1:])
assert sorted(a) == sorted(b), f"strips differ: {sorted(a)} vs {sorted(b)}"
for strip in a:
    assert len(a[strip]) == len(b[strip]), f"{strip}: {len(a[strip])} vs {len(b[strip])} objects"
    for x, y in zip(a[strip], b[strip]):
        assert x["asset"] == y["asset"], (strip, x["asset"], y["asset"])
        for k in ("n", "e", "scale", "yaw_deg"):
            assert abs(x[k] - y[k]) < 1e-6, (strip, k, x[k], y[k])
        assert abs(x["z"] - y["z"]) < 0.01, (strip, "z", x["z"], y["z"])
print("rebuilt layout identical to", sys.argv[2], {k: len(v) for k, v in a.items()})
PYEOF
fi

# 2. resource log for the whole set (stopped on exit)
if [ $GO -eq 1 ]; then
    /usr/bin/python3 scripts/resource_logger.py --out "$OUT/resources.csv" > "$OUT/resource_logger.log" 2>&1 &
    RLOG=$!; trap 'kill -INT $RLOG 2>/dev/null; wait $RLOG 2>/dev/null' EXIT
    say "resource logger PID $RLOG -> $OUT/resources.csv"
else echo "  [dry] /usr/bin/python3 scripts/resource_logger.py --out $OUT/resources.csv &"; fi

# 3. drives
while IFS=$'\t' read -r name key lane dir speed rep; do
    run_tt "$name" "\"study\": \"sim_readings_20261014\", \"location\": \"$LOC\", \"repeat\": $rep, \"$key\": $lane, \"direction\": \"$dir\", \"v_ref_nominal\": $speed, \"lidar_hz\": 10" \
        --run 1 --layout-dir "$LAY" "--${key//_/-}" "$lane" --direction "$dir" --speed "$speed" \
        --brake-kp 0 --min-throttle 0.02 --stuck-s 5 --lidar-hz 10
done < <(python3 - "$SPEC" "$LOC" "$FILTER" <<'PYEOF'
import json, re, sys
for d in json.load(open(sys.argv[1]))["drives"]:
    if d["location"] == sys.argv[2] and re.search(sys.argv[3], d["name"]):
        key = "lane_e" if "lane_e" in d else "lane_n"
        print(f"{d['name']}\t{key}\t{d[key]}\t{d['direction']}\t{d['v_ref']}\t{d['repeat']}")
PYEOF
)
say "done: $MAN; restart the drone follower after the set (scripts/run_australia_simulation.sh follow)"

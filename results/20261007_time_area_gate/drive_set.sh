#!/usr/bin/env bash
# Fresh seed-4 time/stall/area experiment. Dry run by default; --go moves only the simulated Husky.
source /home/holetown/resource_aware_exploration/results/20261003_power_model/validation/common.sh
D=results/20261007_time_area_gate
SPEC=$D/specs.json
LAY=$D/track_seed4

start_out() {
    OUT=$D/runs/$(date -u +%Y%m%d_%H%M%S)_seed4
    if [ $GO -eq 1 ]; then mkdir -p "$OUT"; else OUT=$D/runs/DRYRUN_seed4; fi
    MAN=$OUT/manifest.jsonl
    say "output folder: $OUT (manifest: $MAN)"
}

preflight
[ -f "$SPEC" ] && [ -f "$LAY/layout.json" ] && [ -f "$D/predictions_frozen.json" ] &&
    [ -f "$D/geometry_pre_drive/plans.json" ] || die "layout, specs and both frozen predictions are required"
python3 - "$SPEC" "$LAY/layout.json" "$D/predictions_frozen.json" "$D/geometry_pre_drive/plans.json" <<'PYEOF' || die "pre-drive verification failed"
import json, sys
spec, layout, risk, geo = (json.load(open(p)) for p in sys.argv[1:])
names = {d['name'] for d in spec['drives']}
assert len(spec['drives']) == len(names) == 30
assert layout['seed'] == 4 and layout['order'] == ['coarse_rock', 'fine_gravel', 'smooth']
assert set(risk['drives']) == names
assert set(geo['plans']['seed4']['paths']) == names
assert geo['area_region'] == 'survey_known_cells'
print('verified: seed 4, 30 frozen route risks and survey-known area predictions')
PYEOF
start_out
while IFS=$'\t' read -r name east speed round; do
    tag=${name%01}
    run_tt "$tag" "\"study\": \"time_area_gate\", \"layout\": \"seed4\", \"round\": $round, \"lane_e\": $east, \"v_ref_nominal\": $speed, \"lidar_hz\": 10" \
        --run 1 --layout-dir "$LAY" --lane-e "$east" --direction south --speed "$speed" \
        --brake-kp 0 --min-throttle 0.02 --stuck-s 5 --lidar-hz 10
done < <(python3 - "$SPEC" <<'PYEOF'
import json, sys
for d in json.load(open(sys.argv[1]))['drives']:
    print(f"{d['name']}\t{d['lane_e']}\t{d['v_ref']}\t{d['round']}")
PYEOF
)
say "done: $MAN; restart the drone follower after the set"

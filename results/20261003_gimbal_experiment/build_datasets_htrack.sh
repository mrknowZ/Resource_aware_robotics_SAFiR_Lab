#!/usr/bin/env bash
# E5 variant (code review finding M3, requested by the main session 2026-10-03): build_datasets.sh's drone recipe
# UNCHANGED except --drone-projection level --drone-ground husky_track (per frame, ground plane at the Husky track
# height nearest the boresight point) — the ground model of the 2026-10-02 *_tiltreg sets, so E5 can be compared with
# them on the same ground model. As W5 (results/20261002_paper_completion/registration/build_w5.sh), the front set is
# NOT rebuilt: pairing uses the standard build's 20261003_gimbal_loc{L}_front_p15w2_raw (the front view does not depend
# on the drone projection). Run build_datasets.sh <L> first. Usage: build_datasets_htrack.sh A|C|D|merge
set -u
REPO=/home/holetown/resource_aware_exploration; cd "$REPO"
PY=/home/holetown/ros2_env/bin/python3
G=results/20261003_gimbal_experiment; OUT=$G/datasets; mkdir -p $OUT
GATES="--gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35"
PROJ="--drone-projection level --drone-ground husky_track"
if [ "$1" = merge ]; then
  for v in drone front; do
    $PY scripts/merge_datasets.py 20261003_gimbal_pair_${v}_ACD_htrack 20261003_gimbal_locA_pair_${v}_htrack:A 20261003_gimbal_locC_pair_${v}_htrack:C 20261003_gimbal_locD_pair_${v}_htrack:D
  done; exit 0
fi
L=$1; LAYOUT=$G/track_$L/layout.json
CAPS=$($PY - "$L" <<'PYEOF'
import glob, json, sys, os
L = sys.argv[1]; best = {}
for d in sorted(glob.glob(f'experiments/20261003_*_pg{L}_run*_capture')):
    run = os.path.basename(d).split('_', 2)[2].rsplit('_capture', 1)[0]
    try:
        c = json.load(open(f'{d}/check.json'))
    except FileNotFoundError:
        print(f'{d}: no check.json -> skipped', file=sys.stderr); continue
    if c.get('gate_failures'):
        print(f'{d}: gate failures {c["gate_failures"]} -> skipped', file=sys.stderr); continue
    m = json.load(open(f'{d}/metadata.json'))
    if not str(m.get('drone_camera', '')).startswith('software gimbal'):
        print(f'{d}: not a gimballed capture -> skipped', file=sys.stderr); continue
    best[run] = d
print(' '.join(f'--capture {d}:{r}:track_{L}:{d}/airsim_settings.json' for r, d in sorted(best.items())))
PYEOF
)
echo "captures: $CAPS"; [ -z "$CAPS" ] && exit 3
SET=$(echo $CAPS | awk '{print $2}' | cut -d: -f4)
d=20261003_gimbal_loc${L}_drone_p15w2_htrack
$PY scripts/positive_control_pipeline.py $d --results-name 20261003_gimbal_experiment/datasets/$d --layout $LAYOUT \
  --settings $SET $CAPS --steps dataset,labels,oracle $GATES --patch-m 1.5 --spacing-m 0.3 --imu-from-motion --imu-gaps-per-window \
  --label-window-min-s 2.0 --multi-view $PROJ
$PY scripts/pc_registration_check.py $d --views --out $OUT/registration
$PY scripts/pc_exclude_samples.py $d ${d}_clean --exclude-from $OUT/registration/registration_$d.json \
  --reason "Husky visible inside the patch in the source drone frame (bumper rule, pc_registration_check.py --views, margin 1.2 m; level projection, husky_track ground)"
f=20261003_gimbal_loc${L}_front_p15w2_raw
[ -d datasets/$f ] || { echo "missing datasets/$f: run build_datasets.sh $L first"; exit 4; }
$PY scripts/pair_view_datasets.py ${d}_clean $f 20261003_gimbal_loc${L}_pair_drone_htrack 20261003_gimbal_loc${L}_pair_front_htrack
echo "=== done $L htrack"

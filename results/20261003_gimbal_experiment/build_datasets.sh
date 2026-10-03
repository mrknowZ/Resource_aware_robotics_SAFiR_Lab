#!/usr/bin/env bash
# E5 datasets from the GIMBALLED captures (pg{L}_run*): W2's recipe (results/20261002_paper_completion/datasets/
# build_location.sh) unchanged — patch 1.5 m, spacing 0.3 m, the 2026-09-26 gate overrides, --imu-from-motion,
# --imu-gaps-per-window, window >= 2 s (declared deviation), multi-view, robot-in-patch removal, front twin, pairing —
# with the default LEVEL drone projection (correct for a nadir-stabilised camera). Then the bumper registration check
# (G2) and the merge. Usage: build_datasets.sh A|C|D|merge
set -u
REPO=/home/holetown/resource_aware_exploration; cd "$REPO"
PY=/home/holetown/ros2_env/bin/python3
G=results/20261003_gimbal_experiment; OUT=$G/datasets; mkdir -p $OUT
GATES="--gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35"
if [ "$1" = merge ]; then
  for v in drone front; do
    $PY scripts/merge_datasets.py 20261003_gimbal_pair_${v}_ACD 20261003_gimbal_locA_pair_${v}:A 20261003_gimbal_locC_pair_${v}:C 20261003_gimbal_locD_pair_${v}:D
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
d=20261003_gimbal_loc${L}_drone_p15w2
$PY scripts/positive_control_pipeline.py $d --results-name 20261003_gimbal_experiment/datasets/$d --layout $LAYOUT \
  --settings $SET $CAPS --steps dataset,labels,oracle $GATES --patch-m 1.5 --spacing-m 0.3 --imu-from-motion --imu-gaps-per-window \
  --label-window-min-s 2.0 --multi-view
$PY scripts/pc_registration_check.py $d --views --out $OUT/registration
$PY scripts/pc_exclude_samples.py $d ${d}_clean --exclude-from $OUT/registration/registration_$d.json \
  --reason "Husky visible inside the patch in the source drone frame (bumper rule, pc_registration_check.py --views, margin 1.2 m)"
f=20261003_gimbal_loc${L}_front_p15w2_raw
$PY scripts/build_front_dataset.py datasets/$d datasets/$f
$PY scripts/pair_view_datasets.py ${d}_clean $f 20261003_gimbal_loc${L}_pair_drone 20261003_gimbal_loc${L}_pair_front
.venv-terrain/bin/python scripts/drone_tilt_registration_check.py $d --out $G/registration
echo "=== done $L"

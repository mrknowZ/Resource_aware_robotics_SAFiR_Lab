#!/usr/bin/env bash
# W2: paper-config datasets for W1's new captures (drone 20 m + front camera 2 Hz + control log) at location A|C|D.
# Uses only captures whose check.json has no gate failures (latest attempt per run index). Same settings as
# build_regionA.sh (patch 1.5, spacing 0.3, the 2026-09-26 overrides, --imu-from-motion), with the strict paper window
# first (record) and then the declared deviation (window >= 2 s) + multi-view; robot-in-patch removal; front twin;
# pairing; Fig. 3 distance set. --imu-gaps-per-window: an isolated IMU gap > 50 ms rejects only the label windows
# spanning it (4 of 7 C runs were blocked whole otherwise; see docs/knowledge_base/data_pipeline.md). Usage: build_location.sh A|C|D
set -u
REPO=/home/holetown/resource_aware_exploration; cd "$REPO"
PY=/home/holetown/ros2_env/bin/python3
OUT=results/20261002_paper_completion/datasets
L=$1
case $L in
  A) LAYOUT=results/20261002_paper_completion/captures/track_A_rebuild/layout.json ;;
  C) LAYOUT=results/20261002_paper_completion/captures/track_C_rebuild/layout.json ;;
  D) LAYOUT=results/20261002_third_location/track_D/layout.json ;;
  *) echo "usage: $0 A|C|D"; exit 2 ;;
esac
GATES="--gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35"
CAPS=$($PY - "$L" <<'PYEOF'
import glob, json, sys, os
L = sys.argv[1]; best = {}
for d in sorted(glob.glob(f'experiments/2026100[2-9]_*_pc{L}_run*_capture')):
    run = os.path.basename(d).split('_', 2)[2].rsplit('_capture', 1)[0]      # pcD_run01
    try:
        c = json.load(open(f'{d}/check.json'))
    except FileNotFoundError:
        print(f'{d}: no check.json -> skipped', file=sys.stderr); continue
    if c.get('gate_failures'):
        print(f'{d}: gate failures {c["gate_failures"]} -> skipped', file=sys.stderr); continue
    if not os.path.exists(f'{d}/Husky1/control.txt') or not os.path.isdir(f'{d}/Husky1/front_rgb'):
        print(f'{d}: no control.txt or front_rgb -> skipped', file=sys.stderr); continue
    best[run] = d                                                            # later (retry) wins
print(' '.join(f'--capture {d}:{r}:track_{L}:{d}/airsim_settings.json' for r, d in sorted(best.items())))
PYEOF
)
echo "captures: $CAPS"
[ -z "$CAPS" ] && { echo "no valid captures for $L"; exit 3; }
SET=$(echo $CAPS | awk '{print $2}' | cut -d: -f4)
$PY scripts/verify_control_clock.py $(echo $CAPS | tr ' ' '\n' | grep -v -- --capture | cut -d: -f1) --out $OUT/control_clock_$L.json
n=20261002_paper_loc${L}_drone_p15_strict
$PY scripts/positive_control_pipeline.py $n --results-name 20261002_paper_completion/datasets/$n --layout $LAYOUT \
  --settings $SET $CAPS --steps dataset $GATES --patch-m 1.5 --spacing-m 0.3 --imu-from-motion --imu-gaps-per-window
for p in datasets results/20261002_paper_completion/datasets; do [ -e $p/$n ] && mv $p/$n $p/${n}_INVALID_window_too_short; done
d=20261002_paper_loc${L}_drone_p15w2
$PY scripts/positive_control_pipeline.py $d --results-name 20261002_paper_completion/datasets/$d --layout $LAYOUT \
  --settings $SET $CAPS --steps dataset,labels,oracle $GATES --patch-m 1.5 --spacing-m 0.3 --imu-from-motion --imu-gaps-per-window \
  --label-window-min-s 2.0 --multi-view
$PY scripts/pc_registration_check.py $d --views --out $OUT/registration
$PY scripts/pc_exclude_samples.py $d ${d}_clean --exclude-from $OUT/registration/registration_$d.json \
  --reason "Husky visible inside the patch in the source drone frame (bumper rule, pc_registration_check.py --views, margin 1.2 m)"
f=20261002_paper_loc${L}_front_p15w2_raw
$PY scripts/build_front_dataset.py datasets/$d datasets/$f
$PY scripts/pair_view_datasets.py ${d}_clean $f 20261002_paper_loc${L}_pair_drone 20261002_paper_loc${L}_pair_front
g=20261002_paper_loc${L}_front_dist1to10
$PY scripts/build_front_dataset.py datasets/$d datasets/$g --min-distance 0.0 --min-lead 0.0 --max-lead 14.0 \
  --camera-distance-range 1.0 10.0 --multi-view
$PY scripts/positive_control_pipeline.py $g --results-name 20261002_paper_completion/datasets/$g --layout $LAYOUT --steps labels
$PY scripts/expand_views.py $g ${g}_byview
$PY $OUT/bev_height_check.py ${g}_byview $d $OUT/bev_height_check_loc$L.json
$PY $OUT/mpsim_profile.py 20261002_paper_loc${L}_pair_drone $OUT/mpsim_profile_loc$L.json
echo "=== done $L"

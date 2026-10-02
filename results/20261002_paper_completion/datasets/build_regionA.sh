#!/usr/bin/env bash
# W2: paper-config datasets on the Region A front+drone captures of results/20261001_bev_vs_drone (22 runs).
# Same captures, layouts, gate overrides and --imu-from-motion as that study; patch 1.5 m, spacing 0.3 m.
# Usage: build_regionA.sh strict|w2|front|distance   (run from anywhere; logs under this folder)
set -u
REPO=/home/holetown/resource_aware_exploration; cd "$REPO"
PY=/home/holetown/ros2_env/bin/python3
OUT=results/20261002_paper_completion/datasets
GATES="--gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35"
caps() {  # $1 = tt (seed0) | tth (heldout)
  for d in experiments/20261001_00*_bev_${1}_run*_capture; do
    b=$(basename "$d"); r=${b#*_*_}; r=${r%_capture}
    t=tt_seed0; [ "$1" = tth ] && t=tt_seed1
    printf -- "--capture %s:%s:%s:%s/airsim_settings.json " "$d" "$r" "$t" "$d"
  done
}
layout() { [ "$1" = tt ] && echo results/20261001_bev_vs_drone/track_seed0/layout.json || echo results/20261001_bev_vs_drone/track_seed1/layout.json; }
tag() { [ "$1" = tt ] && echo seed0 || echo heldout; }
SET=experiments/20261001_003256_bev_tt_run01_capture/airsim_settings.json
case "$1" in
strict)   # the paper config exactly: window = 1.5 m / speed (expected to be refused by the 2-cycle rule)
  for k in tt tth; do n=20261002_paper_regA_$(tag $k)_drone_p15_strict
    $PY scripts/positive_control_pipeline.py $n --results-name 20261002_paper_completion/datasets/$n \
      --layout $(layout $k) --settings $SET $(caps $k) --steps dataset $GATES --patch-m 1.5 --spacing-m 0.3 --imu-from-motion
  done ;;
w2)       # DEVIATION variant: label window = max(1.5 m / speed, 2.0 s); multi-view
  for k in tt tth; do n=20261002_paper_regA_$(tag $k)_drone_p15w2
    $PY scripts/positive_control_pipeline.py $n --results-name 20261002_paper_completion/datasets/$n \
      --layout $(layout $k) --settings $SET $(caps $k) --steps dataset,labels,oracle $GATES --patch-m 1.5 --spacing-m 0.3 \
      --imu-from-motion --label-window-min-s 2.0 --multi-view
    $PY scripts/pc_registration_check.py $n --views --out $OUT/registration
    $PY scripts/pc_exclude_samples.py $n ${n}_clean --exclude-from $OUT/registration/registration_$n.json \
      --reason "Husky visible inside the patch in the source drone frame (bumper rule, pc_registration_check.py --views, margin 1.2 m)"
  done ;;
front)    # front-camera twin (as the 2026-10-01 study: min distance 1.5 m, max lead 5.5 s), then pairing
  for k in tt tth; do d=20261002_paper_regA_$(tag $k)_drone_p15w2; f=20261002_paper_regA_$(tag $k)_front_p15w2_raw
    $PY scripts/build_front_dataset.py datasets/$d datasets/$f
    $PY scripts/pair_view_datasets.py ${d}_clean $f 20261002_paper_regA_pair_drone_$(tag $k) 20261002_paper_regA_pair_front_$(tag $k)
  done ;;
distance) # paper Fig. 3: every (patch, front frame) with the camera 1-10 m from the patch centre
  for k in tt tth; do d=20261002_paper_regA_$(tag $k)_drone_p15w2; f=20261002_paper_regA_$(tag $k)_front_dist1to10
    $PY scripts/build_front_dataset.py datasets/$d datasets/$f --min-distance 0.0 --min-lead 0.0 --max-lead 14.0 \
      --camera-distance-range 1.0 10.0 --multi-view
  done ;;
*) echo "usage: $0 strict|w2|front|distance"; exit 2 ;;
esac

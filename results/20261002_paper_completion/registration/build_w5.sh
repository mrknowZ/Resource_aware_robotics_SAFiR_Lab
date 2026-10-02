#!/usr/bin/env bash
# W5 (paper completion, 2026-10-02): tilt-aware drone registration datasets + Location D with the replacement runs.
# Identical to W2's recipes (../datasets/build_regionA.sh w2|front, ../datasets/build_location.sh) except:
#   * PROJ="--drone-projection tilt --drone-ground husky_track" for the *_tiltreg drone builds (full drone attitude
#     at the image time composed with the camera mount; local ground = Husky track height at the boresight point);
#   * the front datasets are NOT rebuilt for tiltreg: pairing uses W2's existing *_front_p15w2_raw (front unchanged);
#   * Location D "r7": every pcD capture whose check.json has no gate failures = runs 01 02 04 05 + replacements 09 10 11.
# Usage: build_w5.sh regA_tilt | loc_tilt A|C|D_r7 | locD_r7_level | merge
set -u
REPO=/home/holetown/resource_aware_exploration; cd "$REPO"
PY=/home/holetown/ros2_env/bin/python3
W2=results/20261002_paper_completion/datasets
OUT=results/20261002_paper_completion/registration
RN=20261002_paper_completion/registration/builds
GATES="--gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35"
PROJ="--drone-projection tilt --drone-ground husky_track"
REASON="Husky visible inside the patch in the source drone frame (bumper rule, pc_registration_check.py --views, margin 1.2 m; tilt-aware homography)"

caps_regA() {  # $1 = tt (seed0) | tth (heldout)   -- as build_regionA.sh
  for d in experiments/20261001_00*_bev_${1}_run*_capture; do
    b=$(basename "$d"); r=${b#*_*_}; r=${r%_capture}
    t=tt_seed0; [ "$1" = tth ] && t=tt_seed1
    printf -- "--capture %s:%s:%s:%s/airsim_settings.json " "$d" "$r" "$t" "$d"
  done
}
caps_loc() {   # $1 = A|C|D  -- as build_location.sh (check.json without gate failures, latest attempt per run)
  $PY - "$1" <<'PYEOF'
import glob, json, sys, os
L = sys.argv[1]; best = {}
for d in sorted(glob.glob(f'experiments/2026100[2-9]_*_pc{L}_run*_capture')):
    run = os.path.basename(d).split('_', 2)[2].rsplit('_capture', 1)[0]
    try:
        c = json.load(open(f'{d}/check.json'))
    except FileNotFoundError:
        print(f'{d}: no check.json -> skipped', file=sys.stderr); continue
    if c.get('gate_failures'):
        print(f'{d}: gate failures {c["gate_failures"]} -> skipped', file=sys.stderr); continue
    if not os.path.exists(f'{d}/Husky1/control.txt') or not os.path.isdir(f'{d}/Husky1/front_rgb'):
        print(f'{d}: no control.txt or front_rgb -> skipped', file=sys.stderr); continue
    best[run] = d
print(' '.join(f'--capture {d}:{r}:track_{L}:{d}/airsim_settings.json' for r, d in sorted(best.items())))
PYEOF
}
layout() { case $1 in A) echo results/20261002_paper_completion/captures/track_A_rebuild/layout.json ;;
  C) echo results/20261002_paper_completion/captures/track_C_rebuild/layout.json ;;
  D|D_r7) echo results/20261002_third_location/track_D/layout.json ;; esac; }

drone_build() {  # name layout settings "caps" extra-flags...
  local n=$1 lay=$2 set=$3 caps=$4; shift 4
  $PY scripts/positive_control_pipeline.py $n --results-name $RN/$n --layout $lay --settings $set $caps \
    --steps dataset,labels,oracle $GATES --patch-m 1.5 --spacing-m 0.3 --imu-from-motion \
    --label-window-min-s 2.0 --multi-view "$@"
  $PY scripts/pc_registration_check.py $n --views --out $OUT/robot_check
  $PY scripts/pc_exclude_samples.py $n ${n}_clean --exclude-from $OUT/robot_check/registration_$n.json --reason "$REASON"
}

case "$1" in
regA_tilt)
  for k in tt tth; do tag=seed0; lay=results/20261001_bev_vs_drone/track_seed0/layout.json
    [ $k = tth ] && { tag=heldout; lay=results/20261001_bev_vs_drone/track_seed1/layout.json; }
    n=20261002_paper_regA_${tag}_drone_p15w2_tiltreg
    drone_build $n $lay experiments/20261001_003256_bev_tt_run01_capture/airsim_settings.json "$(caps_regA $k)" $PROJ
    $PY scripts/pair_view_datasets.py ${n}_clean 20261002_paper_regA_${tag}_front_p15w2_raw \
      20261002_paper_regA_pair_drone_${tag}_tiltreg 20261002_paper_regA_pair_front_${tag}_tiltreg
  done
  $PY scripts/merge_datasets.py 20261002_paper_regA_pair_drone_all_tiltreg 20261002_paper_regA_pair_drone_seed0_tiltreg:A 20261002_paper_regA_pair_drone_heldout_tiltreg:A
  $PY scripts/merge_datasets.py 20261002_paper_regA_pair_front_all_tiltreg 20261002_paper_regA_pair_front_seed0_tiltreg:A 20261002_paper_regA_pair_front_heldout_tiltreg:A
  ;;
loc_tilt)      # $2 = A | C | D_r7
  L=$2; base=${L%_r7}; CAPS=$(caps_loc $base); echo "captures: $CAPS"; [ -z "$CAPS" ] && exit 3
  SET=$(echo $CAPS | awk '{print $2}' | cut -d: -f4)
  n=20261002_paper_loc${L}_drone_p15w2_tiltreg
  drone_build $n $(layout $L) $SET "$CAPS" --imu-gaps-per-window $PROJ
  $PY scripts/pair_view_datasets.py ${n}_clean 20261002_paper_loc${L}_front_p15w2_raw \
    20261002_paper_loc${L}_pair_drone_tiltreg 20261002_paper_loc${L}_pair_front_tiltreg
  ;;
locD_r7_level) # build_location.sh D with the 7 valid runs, new names (the 4-run D datasets are kept)
  L=D_r7; CAPS=$(caps_loc D); echo "captures: $CAPS"; [ -z "$CAPS" ] && exit 3
  SET=$(echo $CAPS | awk '{print $2}' | cut -d: -f4); LAY=$(layout D)
  $PY scripts/verify_control_clock.py $(echo $CAPS | tr ' ' '\n' | grep -v -- --capture | cut -d: -f1) --out $OUT/control_clock_$L.json
  n=20261002_paper_loc${L}_drone_p15_strict
  $PY scripts/positive_control_pipeline.py $n --results-name $RN/$n --layout $LAY --settings $SET $CAPS --steps dataset \
    $GATES --patch-m 1.5 --spacing-m 0.3 --imu-from-motion --imu-gaps-per-window
  for p in datasets results/$RN; do [ -e $p/$n ] && mv $p/$n $p/${n}_INVALID_window_too_short; done
  d=20261002_paper_loc${L}_drone_p15w2
  drone_build $d $LAY $SET "$CAPS" --imu-gaps-per-window
  f=20261002_paper_loc${L}_front_p15w2_raw
  $PY scripts/build_front_dataset.py datasets/$d datasets/$f
  $PY scripts/pair_view_datasets.py ${d}_clean $f 20261002_paper_loc${L}_pair_drone 20261002_paper_loc${L}_pair_front
  g=20261002_paper_loc${L}_front_dist1to10
  $PY scripts/build_front_dataset.py datasets/$d datasets/$g --min-distance 0.0 --min-lead 0.0 --max-lead 14.0 \
    --camera-distance-range 1.0 10.0 --multi-view
  $PY scripts/positive_control_pipeline.py $g --results-name $RN/$g --layout $LAY --steps labels
  $PY scripts/expand_views.py $g ${g}_byview
  $PY $W2/bev_height_check.py ${g}_byview $d $OUT/bev_height_check_loc$L.json
  $PY $W2/mpsim_profile.py 20261002_paper_loc${L}_pair_drone $OUT/mpsim_profile_loc$L.json
  ;;
merge)
  for v in drone front; do
    $PY scripts/merge_datasets.py 20261002_paper_pair_${v}_ACD_r7 20261002_paper_locA_pair_${v}:A 20261002_paper_locC_pair_${v}:C 20261002_paper_locD_r7_pair_${v}:D
    $PY scripts/merge_datasets.py 20261002_paper_pair_${v}_ACD_r7_mpsim 20261002_paper_locA_pair_${v}:A 20261002_paper_locC_pair_${v}:C 20261002_paper_locD_r7_pair_${v}:D --require-metric Mp_sim
    $PY scripts/merge_datasets.py 20261002_paper_pair_${v}_ACD_r7_tiltreg 20261002_paper_locA_pair_${v}_tiltreg:A 20261002_paper_locC_pair_${v}_tiltreg:C 20261002_paper_locD_r7_pair_${v}_tiltreg:D
    $PY scripts/merge_datasets.py 20261002_paper_pair_${v}_ACD_r7_tiltreg_mpsim 20261002_paper_locA_pair_${v}_tiltreg:A 20261002_paper_locC_pair_${v}_tiltreg:C 20261002_paper_locD_r7_pair_${v}_tiltreg:D --require-metric Mp_sim
  done ;;
*) echo "usage: $0 regA_tilt | loc_tilt A|C|D_r7 | locD_r7_level | merge"; exit 2 ;;
esac
echo "=== done $*"

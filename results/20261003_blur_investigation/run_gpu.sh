#!/bin/bash
# H8 (d): does the E3 blur gain survive when the test patch has no same-run neighbour in training?
# Same protocol as E3 (scripts/blur_ablation.py -> paper_protocol_cv.py: ResNet18, 100 epochs, seeds 0 1 2, batch 256,
# lr 5e-5, views, best-val), only the fold grouping changes. d0 (no blur) vs d5 (sigma_y 2.103604 px, the E3 d=5 value).
#   G1 tilt-corrected,  5-fold grouped by run_id      G2 uncorrected, 5-fold grouped by run_id
#   G3 tilt-corrected,  train seed0 track -> test permuted held-out track (groups = runs; val = 10 % of training runs)
# Waits for GPU_HOLD to disappear and no capture to run BEFORE starting; paper_protocol_cv.py also checks every epoch.
set -e
cd /home/holetown/resource_aware_exploration
PY=/home/holetown/ros2_env/bin/python3
O=results/20261003_blur_investigation/gpu
HOLD=results/20261002_paper_completion/GPU_HOLD
PAT='run_captures\.sh|tt_capture_run\.py|drive_straight_capture\.py|rae capture|drive_planned_path|follow_path'
wait_free() {
  while [ -e $HOLD ] || pgrep -f "$PAT" > /dev/null; do sleep 60; done
}
mkdir -p $O
D_T=datasets/20261002_paper_regA_pair_drone_all_tiltreg/dataset/dataset.json
D_U=datasets/20261002_paper_regA_pair_drone_all/dataset/dataset.json
COMMON="--metric Mz --models resnet18 --seeds 0 1 2 --epochs 100 --views-field views --device cuda"
run() {  # name dataset sigma extra...
  local name=$1 ds=$2 sig=$3; shift 3
  [ -f $O/$name/summary.json ] && { echo "skip $name"; return; }
  [ -e $O/$name ] && { echo "ERROR $O/$name exists without summary (partial run) - not overwriting"; exit 1; }
  wait_free
  echo "start $name $(date -u +%FT%TZ) commit $(git rev-parse --short HEAD)"
  $PY -u scripts/paper_protocol_cv.py $ds --out $O/$name $COMMON --blur-sigma-px $sig "$@" --note "blur investigation H8(d) $name"
  echo "done $name $(date -u +%FT%TZ)"
}
run G1_tilt_runfold/d00 $D_T 0 --group-field run_id
run G1_tilt_runfold/d05 $D_T 2.103604 --group-field run_id
run G3_tilt_crosstrack/d00 $D_T 0 --group-field run_id --folds-json results/20261003_blur_investigation/folds_crosstrack_tilt.json
run G3_tilt_crosstrack/d05 $D_T 2.103604 --group-field run_id --folds-json results/20261003_blur_investigation/folds_crosstrack_tilt.json
run G2_uncorr_runfold/d00 $D_U 0 --group-field run_id
run G2_uncorr_runfold/d05 $D_U 2.103604 --group-field run_id
echo "ALL GPU DONE $(date -u +%FT%TZ)"

#!/bin/bash
# Cost maps on the held-out track for every transfer-trained checkpoint (3 models x 3 seeds).
set -e
cd /home/holetown/resource_aware_exploration
F=results/20260926_positive_control_eval/T_transfer_seed0_to_heldout/fold_0_seed0_to_heldout
FR=results/20260926_test_track_heldout/frames
FRAMES="$FR/heldout_N19_E5_20m.png $FR/heldout_N19_E8_20m.png $FR/heldout_N29_E5_20m.png $FR/heldout_N29_E8_20m.png $FR/heldout_N39_E5_20m.png $FR/heldout_N39_E8_20m.png"
for s in 0 1 2; do for m in resnet18 dinov2 dinov3; do
  [ -d results/20260930_costmap_heldout/seed$s/$m ] && continue
  /home/holetown/ros2_env/bin/python3 scripts/build_costmap.py --model $m --checkpoint $F/${m}_s${s}_tr/best.pt \
    --frames $FRAMES --layout results/20260926_test_track_heldout/layout.json \
    --truth-dataset datasets/20260926_positive_control_heldout_wingates_clean \
    --out results/20260930_costmap_heldout/seed$s $([ $s = 0 ] && echo --save-patches) 2>&1 | grep -v -i warn
done; done

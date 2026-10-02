#!/bin/bash
# Step 5 (R1): cost maps of Track D from the checkpoints trained ONLY on the Region A seed-0 runs (not retrained),
# exactly as results/20260930_costmap_heldout/run.sh (3 models x 3 seeds), scored against the Track D dataset.
set -e
cd /home/holetown/resource_aware_exploration
F=results/20260926_positive_control_eval/T_transfer_seed0_to_heldout/fold_0_seed0_to_heldout
FR=results/20261002_third_location/track_D/frames
FRAMES=$(ls $FR/trackD_*_20m.png)
OUT=results/20261002_third_location/costmap
for s in 0 1 2; do for m in resnet18 dinov2 dinov3; do
  [ -d $OUT/seed$s/$m ] && continue
  /home/holetown/ros2_env/bin/python3 scripts/build_costmap.py --model $m --checkpoint $F/${m}_s${s}_tr/best.pt \
    --frames $FRAMES --layout results/20261002_third_location/track_D/layout.json \
    --truth-dataset datasets/20261002_third_location_trackD_wingates_clean \
    --start 65 -290 --goal 98 -290 \
    --out $OUT/seed$s $([ $s = 0 ] && echo --save-patches) 2>&1 | grep -v -i warn
done; done

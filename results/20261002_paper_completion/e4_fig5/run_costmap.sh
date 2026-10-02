#!/bin/bash
# E4 (paper Fig. 5): one cost map per metric of field E from the FINAL models (models/20261002_paper_final/, trained on
# Locations A/C/D_r7 only; field E never seen). Paper-config patches: 1.5 m, 0.3 m stride. map_scores.json "truth" =
# surface medians of the TRAINING sites (A/C/D_r7) -- a reference scale only; field E's own measurements come from the
# drives (analyze_drive_test.py). Output: costmap/<metric>/.
set -e
cd /home/holetown/resource_aware_exploration
E=results/20261002_paper_completion/e4_fig5
FRAMES=$(ls $E/field_E/frames/fieldE_*_20m.png)
for spec in "Mz 20261002_paper_pair_drone_ACD_r7" "Momega 20261002_paper_pair_drone_ACD_r7" "Mp_sim 20261002_paper_pair_drone_ACD_r7_mpsim"; do
  set -- $spec
  [ -d $E/costmap/$1 ] && continue
  /home/holetown/ros2_env/bin/python3 scripts/build_costmap.py --model resnet18 \
    --checkpoint models/20261002_paper_final/resnet18_$1/model.pt --frames $FRAMES --layout $E/field_E/layout.json \
    --truth-dataset datasets/$2 --patch-m 1.5 --stride 0.3 \
    --start -3 -273 --goal 47 -273 --out $E/costmap/$1 --save-patches 2>&1 | grep -v -i warn
done

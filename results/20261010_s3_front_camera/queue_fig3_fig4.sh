#!/bin/bash
# Fig. 3 (front-camera error vs distance) and Fig. 4 (drone blur ablation); start when <= 4 trainings run.
cd /home/holetown/resource_aware_exploration
O=results/20261010_s3_front_camera; R=results/20261008_jackal_s3_drone_patches; PY=/home/holetown/ros2_env/bin/python3
while [ $(ps -eo cmd | grep -c "[p]aper_protocol_cv.py") -gt 4 ]; do sleep 60; done
$PY -u scripts/paper_protocol_cv.py datasets/20261010_jackal_s3_pair_front_all/dataset.json --out $O/fig3_front_all_Mz \
  --metric Mz --models resnet18 --seeds 0 --epochs 100 --views-field views --test-all-views \
  --folds-json $R/folds_pair_blocks5.json --group-field site_id --device cuda --note "Fig 3, addendum D" > $O/fig3_front_all_Mz.log 2>&1 &
$PY -u scripts/blur_ablation.py run --dataset datasets/20261010_jackal_s3_pair_drone/dataset.json --out $O/fig4_blur_Mz \
  --metric Mz --capture-glob $O/d435_camera_info --camera-height-m 0.50 --pitch-deg 3.5 --distances 0 2 3 4 5 6 7 8 10 \
  -- --models resnet18 --seeds 0 --epochs 100 --views-field views --folds-json $R/folds_pair_blocks5.json --group-field site_id --device cuda \
  > $O/fig4_blur_Mz.log 2>&1
wait
echo "QUEUE DONE $(date -u +%FT%TZ)"

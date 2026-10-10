#!/bin/bash
# Addendum E (C): camera-mount sensitivity. ResNet18, Mz, 3 seeds; drone and front on each variant's paired patches.
cd /home/holetown/resource_aware_exploration
O=results/20261010_s3_front_camera/sensitivity; PY=/home/holetown/ros2_env/bin/python3
F=results/20261008_jackal_s3_drone_patches/folds_pair_blocks5.json
for V in h0.45_up2.0 h0.45_up5.0 h0.55_up2.0 h0.55_up5.0; do for K in drone front; do
  while [ $(ps -eo cmd | grep -c "[p]aper_protocol_cv.py") -ge 5 ]; do sleep 30; done
  $PY -u scripts/paper_protocol_cv.py datasets/20261010_jackal_s3_sens_${V}_pair_${K}/dataset.json --out $O/${V}_${K}_Mz \
    --metric Mz --models resnet18 --seeds 0 1 2 --epochs 100 --views-field views --folds-json $F --group-field site_id \
    --device cuda --note "addendum E sensitivity $V $K" > $O/${V}_${K}_Mz.log 2>&1 &
  sleep 60
done; done
wait; echo "SENS DONE $(date -u +%FT%TZ)"

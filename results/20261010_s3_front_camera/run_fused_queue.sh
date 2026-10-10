#!/bin/bash
# Addendum E (B2): fused drone|front input, ResNet18, 3 seeds, Mz / Momega / E_motor_J.
cd /home/holetown/resource_aware_exploration
O=results/20261010_s3_front_camera; PY=/home/holetown/ros2_env/bin/python3; F=results/20261008_jackal_s3_drone_patches/folds_pair_blocks5.json
for M in Mz Momega E_motor_J; do
  while [ $(ps -eo cmd | grep -c "[p]aper_protocol_cv.py") -ge 5 ]; do sleep 30; done
  $PY -u scripts/paper_protocol_cv.py datasets/20261010_jackal_s3_pair_fused/dataset.json --out $O/pair_fused_$M --metric $M \
    --models resnet18 --seeds 0 1 2 --epochs 100 --views-field views --folds-json $F --group-field site_id --device cuda \
    --note "addendum E B2 fused drone|front" > $O/pair_fused_$M.log 2>&1 &
  sleep 60
done; wait; echo "FUSED DONE $(date -u +%FT%TZ)"

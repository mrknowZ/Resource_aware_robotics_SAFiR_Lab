#!/bin/bash
# Addendum I: prior-map cross-day test, GPU, small -> big (DINOv2, DINOv3 frozen; then ResNet18 fine-tuned), 3 seeds.
cd /home/holetown/resource_aware_exploration
O=results/20261011_prior_map_cross_day; PY=/home/holetown/ros2_env/bin/python3; D=datasets/20261011_prior_map_v5
for MODEL in dinov2 dinov3 resnet18; do
  for M in Mz Momega E_motor_J; do
    $PY -u scripts/paper_protocol_cv.py $D/dataset.json --out $O/${MODEL}_$M --metric $M --models $MODEL --seeds 0 1 2 --epochs 100 \
      --folds-json $D/folds_cross_day.json --group-field site_id --device cuda --record-fields session recording terrain \
      --note "addendum I prior-map cross-day" > $O/${MODEL}_$M.log 2>&1 &
  done
  wait; echo "$MODEL DONE $(date -u +%FT%TZ)"
done
echo "ALL DONE $(date -u +%FT%TZ)"

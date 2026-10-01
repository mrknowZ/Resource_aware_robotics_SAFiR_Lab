#!/bin/bash
# Drone vs front-camera (BEV) evaluation on identical paired samples. Same protocol as 2026-09-26/28
# (3 seeds, 40 epochs, lr 5e-5, ResNet18 fine-tuned from ImageNet, DINOv2/DINOv3 frozen + head, colour ridge, constant).
set -e
cd /home/holetown/resource_aware_exploration
PY=/home/holetown/ros2_env/bin/python3
W=models/pretrained/resnet18_imagenet1k_v1.pth
R=results/20261001_bev_vs_drone/eval
mkdir -p $R
echo "start $(date -u +%FT%TZ) commit $(git rev-parse --short HEAD)"
for V in drone front; do
  $PY -u scripts/loro_cv.py datasets/20261001_bev_pair_${V}_seed0/dataset/dataset.json $R/${V}_loro \
    --metric Mz --seeds 0 1 2 --epochs 40 --device cuda --models resnet18 dinov2 dinov3 --resnet-weights $W --ridge
  echo "$V loro done $(date -u +%FT%TZ)"
  $PY -u scripts/split_cv.py datasets/20261001_bev_pair_${V}_transfer/dataset/dataset.json $R/${V}_transfer \
    --folds results/20261001_bev_vs_drone/splits/transfer_folds.json \
    --metric Mz --seeds 0 1 2 --epochs 40 --device cuda --models resnet18 dinov2 dinov3 --resnet-weights $W --ridge
  echo "$V transfer done $(date -u +%FT%TZ)"
done
echo "ALL DONE $(date -u +%FT%TZ)"

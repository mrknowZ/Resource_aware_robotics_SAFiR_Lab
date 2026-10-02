#!/bin/bash
# E3 (paper Fig. 4) on the existing Region A drone patches (2.5 m, 64 px). Vertical Gaussian blur, sigma from
# blur_table.json (front-camera ground-pixel height at d = 0..10 m); ResNet18 paper protocol (100 epochs, seeds 0 1 2,
# 5-fold grouped by patch_id, identical folds for every d); same blur at test. Mz.
set -e
cd /home/holetown/resource_aware_exploration
PY=/home/holetown/ros2_env/bin/python3
R=results/20261002_paper_completion/e3_blur/regionA_existing
echo "start $(date -u +%FT%TZ) commit $(git rev-parse --short HEAD)"
$PY -u scripts/blur_ablation.py run --dataset datasets/20261001_bev_pair_drone_transfer/dataset/dataset.json --out $R \
  --metric Mz -- --models resnet18 --seeds 0 1 2 --epochs 100 --device cuda
$PY scripts/blur_ablation.py report --out $R
echo "ALL DONE $(date -u +%FT%TZ)"

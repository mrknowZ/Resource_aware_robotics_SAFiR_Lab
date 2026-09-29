#!/bin/bash
# Mω (Momega) evaluation, identical to the 2026-09-26 Mz positive-control protocol except --metric.
set -e
cd /home/holetown/resource_aware_exploration
PY=/home/holetown/ros2_env/bin/python3
W=models/pretrained/resnet18_imagenet1k_v1.pth
echo "start $(date -u +%FT%TZ) commit $(git rev-parse --short HEAD)"
$PY -u scripts/loro_cv.py datasets/20260926_positive_control_wingates_clean/dataset/dataset.json \
  results/20260928_momega_eval/loro_primary --metric Momega --seeds 0 1 2 --epochs 40 --device cuda \
  --models resnet18 dinov2 dinov3 --resnet-weights $W --ridge
echo "loro done $(date -u +%FT%TZ)"
$PY -u scripts/split_cv.py datasets/20260926_positive_control_transfer_wingates_clean/dataset/dataset.json \
  results/20260928_momega_eval/transfer_seed0_to_heldout --folds results/20260926_positive_control_eval/splits/transfer_folds.json \
  --metric Momega --seeds 0 1 2 --epochs 40 --device cuda --models resnet18 dinov2 dinov3 --resnet-weights $W --ridge
echo "transfer done $(date -u +%FT%TZ)"

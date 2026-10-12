#!/bin/bash
# Addendum N: whole-image tests with DINOv3 and frozen ResNet18 (DINOv2 results already exist). GPU.
cd /home/holetown/resource_aware_exploration; export HF_HUB_OFFLINE=1; PY=.venv-terrain/bin/python; L=results/20261012_backbone_comparison
$PY -u scripts/field/dino_token_clusters.py > $L/clusters.log 2>&1; echo "clusters DONE $(date -u +%T)"
for B in dinov3 resnet18; do
  BACKBONE=$B $PY -u scripts/field/dino_whole_frame.py > $L/whole_frame_$B.log 2>&1; echo "whole_frame $B DONE $(date -u +%T)"
  BACKBONE=$B $PY -u scripts/field/raw_image_dataset.py > $L/raw_image_$B.log 2>&1; echo "raw_image $B DONE $(date -u +%T)"
done
echo "ALL DONE $(date -u +%T)"

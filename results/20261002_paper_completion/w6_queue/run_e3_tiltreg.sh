#!/bin/bash
# E3 blur ablation on the tilt-registered Region A drone set (H_mis prediction 3), same settings as W3's E3 run
# (ResNet18, seeds 0 1 2, 100 epochs, views). GPU guard inside paper_protocol_cv.py.
cd /home/holetown/resource_aware_exploration
PY=/home/holetown/ros2_env/bin/python3; R=results/20261002_paper_completion
$PY scripts/blur_ablation.py run --dataset datasets/20261002_paper_regA_pair_drone_all_tiltreg/dataset/dataset.json \
  --out $R/e3_blur/regionA_p15_tiltreg --metric Mz -- --models resnet18 --seeds 0 1 2 --epochs 100 --views-field views --device cuda
$PY scripts/blur_ablation.py report --out $R/e3_blur/regionA_p15_tiltreg
echo "E3 TILTREG ALL DONE $(date -u +%FT%TZ)"

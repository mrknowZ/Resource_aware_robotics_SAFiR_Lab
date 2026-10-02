#!/bin/bash
# E1 validation run of the paper-protocol runner on the EXISTING Region A paired datasets (2.5 m patches, 0.5 m
# spacing, 22 runs, 888 paired samples; results/20261001_bev_vs_drone/). Protocol (P): 5-fold grouped by patch_id,
# 90/10 train/val, 100 epochs (fixed from pilot_epochs/, validation curves only), best-val checkpoint, seeds 0 1 2.
set -e
cd /home/holetown/resource_aware_exploration
PY=/home/holetown/ros2_env/bin/python3
R=results/20261002_paper_completion/e1_table1/regionA_existing
echo "start $(date -u +%FT%TZ) commit $(git rev-parse --short HEAD)"
for M in Mz Momega; do
  for V in drone front; do
    $PY -u scripts/paper_protocol_cv.py datasets/20261001_bev_pair_${V}_transfer/dataset/dataset.json \
      --out $R/${V}_${M} --metric $M --models resnet18 dinov2 dinov3 --seeds 0 1 2 --epochs 100 \
      --device cuda --note "E1 Region A existing 2.5 m pairs, view=$V"
    $PY scripts/bootstrap_eval.py $R/${V}_${M} --dataset $R/${V}_${M}/cluster_map.json > /dev/null
    echo "$V $M done $(date -u +%FT%TZ)"
  done
  $PY scripts/compare_views.py --drone $R/drone_${M} --front $R/front_${M} --dataset $R/drone_${M}/cluster_map.json \
    --surfaces datasets/20261001_bev_pair_drone_transfer/surface_labels.json --out $R/compare_${M}
done
echo "ALL DONE $(date -u +%FT%TZ)"

#!/bin/bash
# ResNet18 like the paper (fine-tuned, ImageNet init, 256 px, batch 256, lr 5e-5, 100 epochs, 3 seeds), drone vs front
# patches of the SAME 887 places, front re-cut with the depth-measured mount; same spatial folds as Table I. GPU.
cd /home/holetown/resource_aware_exploration
O=results/20261012_SAFIR_dataset/resnet18_drone_front; PY=/home/holetown/ros2_env/bin/python3; D=datasets/20261012_SAFIR_dataset/patches
for V in drone front; do
  for M in Mz Momega E_batt_J E_motor_J; do
    $PY -u scripts/paper_protocol_cv.py $D/pair_$V/dataset.json --out $O/${V}_$M --metric $M --models resnet18 --seeds 0 1 2 --epochs 100 \
      --folds-json results/20261008_jackal_s3_drone_patches/folds_pair_blocks5.json --group-field site_id --device cuda \
      --note "SAFiR dataset 2026-10-12: $V patches, depth-measured mount" > $O/${V}_$M.log 2>&1 &
  done
  wait; echo "$V DONE $(date -u +%T)"
done
echo "ALL DONE $(date -u +%T)"

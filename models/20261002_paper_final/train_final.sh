#!/usr/bin/env bash
# Final per-metric ResNet18 models for E4 (paper Fig. 5), pooled Locations A/C/D_r7, level registration (pre-registered
# default; tilt-registered models only if the E1 tiltreg comparison shows it better). Paper protocol, seed 0, 100 epochs.
cd /home/holetown/resource_aware_exploration
PY=/home/holetown/ros2_env/bin/python3; M=models/20261002_paper_final; D=datasets
for spec in "Mz 20261002_paper_pair_drone_ACD_r7" "Momega 20261002_paper_pair_drone_ACD_r7" "Mp_sim 20261002_paper_pair_drone_ACD_r7_mpsim"; do
  set -- $spec
  echo "=== $(date -u +%T) start resnet18_$1"
  $PY scripts/paper_final_train.py $D/$2/dataset/dataset.json --out $M/resnet18_$1 --metric $1 --model resnet18 --seed 0 \
    --epochs 100 --views-field views --device cuda --note "E4 final model, pooled A/C/D_r7, level registration"
  echo "=== $(date -u +%T) done resnet18_$1 rc=$?"
done

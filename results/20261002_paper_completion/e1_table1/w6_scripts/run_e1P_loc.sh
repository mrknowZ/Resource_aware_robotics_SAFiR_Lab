#!/bin/bash
# W6: E1 protocol (P) at one new location (front camera pitch 0 deg): 5-fold by patch_id, 100 epochs, best-val,
# seeds 0 1 2, ResNet18 + DINOv2 + DINOv3, Mz and Momega, both views. GPU guard inside paper_protocol_cv.py.
# usage: run_e1P_loc.sh L   (L = A | C | D)
set -e
cd /home/holetown/resource_aware_exploration
PY=/home/holetown/ros2_env/bin/python3
L=$1
E=results/20261002_paper_completion/e1_table1/loc${L}_p15
DS=datasets/20261002_paper_loc${L}_pair
echo "start loc$L $(date -u +%FT%TZ) commit $(git rev-parse --short HEAD)"
for M in Mz Momega; do
  for V in drone front; do
    O=$E/${V}_${M}
    [ -f $O/summary.json ] || $PY -u scripts/paper_protocol_cv.py ${DS}_${V}/dataset/dataset.json --out $O \
      --metric $M --models resnet18 dinov2 dinov3 --seeds 0 1 2 --epochs 100 --views-field views --device cuda \
      --note "W6 E1 (P) location $L (front pitch 0 deg), view=$V"
    $PY scripts/bootstrap_eval.py $O --dataset $O/cluster_map.json > /dev/null
    echo "E1 loc$L $V $M done $(date -u +%FT%TZ)"
  done
done
$PY scripts/paper_table1.py --root $E --metrics Mz Momega --out $E/table1 \
  --surfaces ${DS}_drone/surface_labels.json --title "Location $L (front camera 0 deg), protocol (P)"
echo "ALL DONE loc$L $(date -u +%FT%TZ)"

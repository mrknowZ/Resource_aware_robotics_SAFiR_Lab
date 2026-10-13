#!/bin/bash
# Paper Fig. 3 on the REAL Jackal: ResNet18 (paper protocol, 3 seeds) trained on front-camera patches from ALL distances
# (depth-measured mount), every test view predicted -> error per camera-distance bin. Same 5 spatial folds as Table I. GPU.
cd /home/holetown/resource_aware_exploration
O=results/20261013_fig3_distance; PY=/home/holetown/ros2_env/bin/python3; D=datasets/20261012_SAFIR_dataset/patches
for M in Mz Momega; do
  $PY -u scripts/paper_protocol_cv.py $D/pair_front_all/dataset.json --out $O/front_all_$M --metric $M --models resnet18 \
    --seeds 0 1 2 --epochs 100 --views-field views --test-all-views \
    --folds-json results/20261008_jackal_s3_drone_patches/folds_pair_blocks5.json --group-field site_id --device cuda \
    --note "Fig 3: front camera all distances, depth-measured mount" > $O/front_all_$M.log 2>&1 &
done
wait; echo "ALL DONE $(date -u +%T)"

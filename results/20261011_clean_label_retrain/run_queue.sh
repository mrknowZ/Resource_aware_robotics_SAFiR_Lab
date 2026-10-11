#!/bin/bash
# Addendum J: clean (steady) labels; J1 within-s3 40 m blocks, J2 cross-day s3 -> s1+s2. GPU, small -> big, 3 seeds.
cd /home/holetown/resource_aware_exploration
O=results/20261011_clean_label_retrain; PY=/home/holetown/ros2_env/bin/python3; D=datasets/20261011_prior_map_v6_steady
for MODEL in dinov2 dinov3 resnet18; do
  for M in Mz Momega; do
    for T in J1:folds_s3_blocks5.json J2:folds_cross_day.json; do
      N=${T%%:*}; F=${T##*:}
      $PY -u scripts/paper_protocol_cv.py $D/dataset.json --out $O/${N}_${MODEL}_$M --metric $M --models $MODEL --seeds 0 1 2 --epochs 100 \
        --folds-json $D/$F --group-field site_id --device cuda --record-fields session recording terrain block40 \
        --note "addendum J clean labels $N" > $O/${N}_${MODEL}_$M.log 2>&1 &
    done
  done
  wait; echo "$MODEL DONE $(date -u +%FT%TZ)"
done
echo "ALL DONE $(date -u +%FT%TZ)"

#!/bin/bash
# Paper Mp (battery energy per patch, eq. 4) on the REAL Jackal, steady labels (dataset v6_steady).
# Targets: E_batt_J (= paper Mp: integral of battery V*I over the patch window, 1 Hz power topic interpolated)
#          E_batt_drive_J (E_batt_J minus the session's idle power x time).
# J1 within s3 (5 folds, 40 m blocks); J2 cross-day s3 -> s1 + s2. GPU, 3 seeds, small -> big.
cd /home/holetown/resource_aware_exploration
O=results/20261012_battery_mp_training; PY=/home/holetown/ros2_env/bin/python3; D=datasets/20261011_prior_map_v6_steady
for MODEL in dinov2 dinov3 resnet18; do
  for M in E_batt_J E_batt_drive_J; do
    for T in J1:folds_s3_blocks5.json J2:folds_cross_day.json; do
      N=${T%%:*}; F=${T##*:}
      $PY -u scripts/paper_protocol_cv.py $D/dataset.json --out $O/${N}_${MODEL}_$M --metric $M --models $MODEL --seeds 0 1 2 --epochs 100 \
        --folds-json $D/$F --group-field site_id --device cuda --record-fields session recording terrain block40 \
        --note "paper Mp from battery, $N" > $O/${N}_${MODEL}_$M.log 2>&1 &
    done
  done
  wait; echo "$MODEL DONE $(date -u +%FT%TZ)"
done
echo "ALL DONE $(date -u +%FT%TZ)"

#!/bin/bash
# W6 single evaluation job: paper_protocol_cv.py (protocol fixed by W3: 100 epochs, best-val, seeds 0 1 2, batch 256,
# lr 5e-5, views sampled per step; GPU guard inside) + bootstrap_eval.py.
# usage: job.sh OUT DATASET_NAME METRIC NOTE [extra paper_protocol_cv args...]
set -e
cd /home/holetown/resource_aware_exploration
PY=/home/holetown/ros2_env/bin/python3
O=$1; DS=$2; M=$3; NOTE=$4; shift 4
mkdir -p $(dirname $O)
if [ ! -f $O/summary.json ]; then
  [ -e $O ] && mv $O ${O}_INCOMPLETE_$(date -u +%H%M%S)
  $PY -u scripts/paper_protocol_cv.py datasets/$DS/dataset/dataset.json --out $O --metric $M \
    --models resnet18 dinov2 dinov3 --seeds 0 1 2 --epochs 100 --views-field views --device cuda --note "$NOTE" "$@" \
    > $(dirname $O)/$(basename $O).log 2>&1
fi
$PY scripts/bootstrap_eval.py $O --dataset $O/cluster_map.json > /dev/null
echo "done $O $(date -u +%FT%TZ)"

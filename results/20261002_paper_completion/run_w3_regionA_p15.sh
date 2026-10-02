#!/bin/bash
# W3 GPU queue for the paper-config (1.5 m) Region A datasets of W2, then the 2.5 m runner validation.
# Every paper_protocol_cv.py run yields the GPU while a capture/drive runs or results/20261002_paper_completion/GPU_HOLD
# exists (checked every epoch). Protocol fixed before results: 100 epochs, best-val, seeds 0 1 2, batch 256, lr 5e-5.
set -e
cd /home/holetown/resource_aware_exploration
PY=/home/holetown/ros2_env/bin/python3
E=results/20261002_paper_completion
DS=datasets/20261002_paper_regA
echo "start $(date -u +%FT%TZ) commit $(git rev-parse --short HEAD)"
# ---- E1 (P): 5-fold by patch_id, one view sampled per step, canonical view at test
for M in Mz Momega; do
  for V in drone front; do
    O=$E/e1_table1/regionA_p15/${V}_${M}
    [ -f $O/summary.json ] || $PY -u scripts/paper_protocol_cv.py ${DS}_pair_${V}_all/dataset/dataset.json --out $O \
      --metric $M --models resnet18 dinov2 dinov3 --seeds 0 1 2 --epochs 100 --views-field views --device cuda \
      --note "E1 (P) Region A paper-config 1.5 m, view=$V"
    $PY scripts/bootstrap_eval.py $O --dataset $O/cluster_map.json > /dev/null
    echo "E1 $V $M done $(date -u +%FT%TZ)"
  done
done
$PY scripts/paper_table1.py --root $E/e1_table1/regionA_p15 --metrics Mz Momega --out $E/e1_table1/regionA_p15/table1 \
  --surfaces ${DS}_pair_drone_all/surface_labels.json --location-field location --title "Region A, protocol (P)"
# ---- E2: front patches with every view 1-10 m from the camera; all views of a test patch predicted
for M in Mz Momega; do
  O=$E/e2_distance/regionA_p15/front_${M}
  [ -f $O/summary.json ] || $PY -u scripts/paper_protocol_cv.py ${DS}_seed0_front_dist1to10/dataset/dataset.json \
    ${DS}_heldout_front_dist1to10/dataset/dataset.json --out $O --metric $M --models resnet18 dinov2 dinov3 \
    --seeds 0 1 2 --epochs 100 --views-field views --test-all-views --device cuda --note "E2 distance, front 1-10 m"
  $PY scripts/distance_ablation_report.py --front $O --uav $E/e1_table1/regionA_p15/drone_${M} --out $O/report
  echo "E2 $M done $(date -u +%FT%TZ)"
done
# ---- E3: vertical blur of the drone patches (and all their views), ResNet18, Mz
$PY -u scripts/blur_ablation.py run --dataset ${DS}_pair_drone_all/dataset/dataset.json --out $E/e3_blur/regionA_p15 \
  --metric Mz -- --models resnet18 --seeds 0 1 2 --epochs 100 --views-field views --device cuda
$PY scripts/blur_ablation.py report --out $E/e3_blur/regionA_p15
echo "E3 done $(date -u +%FT%TZ)"
# ---- runner validation on the 2.5 m pairs of results/20261001_bev_vs_drone (no views)
R=$E/e1_table1/regionA_existing
for M in Mz Momega; do
  for V in drone front; do
    [ -f $R/${V}_${M}/summary.json ] || $PY -u scripts/paper_protocol_cv.py datasets/20261001_bev_pair_${V}_transfer/dataset/dataset.json \
      --out $R/${V}_${M} --metric $M --models resnet18 dinov2 dinov3 --seeds 0 1 2 --epochs 100 --device cuda \
      --note "E1 runner validation, Region A 2.5 m pairs, view=$V"
    $PY scripts/bootstrap_eval.py $R/${V}_${M} --dataset $R/${V}_${M}/cluster_map.json > /dev/null
  done
done
$PY scripts/paper_table1.py --root $R --metrics Mz Momega --out $R/table1 \
  --surfaces datasets/20261001_bev_pair_drone_transfer/surface_labels.json --title "Region A 2.5 m (runner validation)"
echo "ALL DONE $(date -u +%FT%TZ)"

#!/bin/bash
# E5 evaluation: identical protocol to 2026-10-02 (w6_queue/job.sh: paper_protocol_cv 100 epochs, best-val, seeds 0 1 2,
# ResNet18 + DINOv2 + DINOv3, views; GPU guard) on the gimballed pairs. lane P = paper 5-fold, lane S = strict LOLO.
cd /home/holetown/resource_aware_exploration
G=results/20261003_gimbal_experiment; Q=results/20261002_paper_completion/w6_queue
F="--folds-json results/20261002_paper_completion/e1_strict/folds_lolo_ACD.json"
# usage: run_training.sh P|S drone|front   (4 lanes in parallel)
V=$2
case $1 in
  P) for M in Mz Momega; do $Q/job.sh $G/e1_P/${V}_$M 20261003_gimbal_pair_${V}_ACD $M "E5 gimbal, pooled A/C/D, protocol P"; done ;;
  S) for M in Mz Momega; do $Q/job.sh $G/e1_S/${V}_$M 20261003_gimbal_pair_${V}_ACD $M "E5 gimbal, strict LOLO" $F; done ;;
esac
echo "LANE $1 $2 ALL DONE $(date -u +%FT%TZ)"

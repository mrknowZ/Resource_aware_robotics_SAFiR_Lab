#!/bin/bash
# W6 resume queue (main session, 2026-10-02 evening): the W6 PAUSED commands, unchanged protocol (job.sh: 100 epochs,
# best-val, seeds 0 1 2, ResNet18 + DINOv2 + DINOv3, GPU guard: pauses while GPU_HOLD exists or a capture runs),
# run as three parallel lanes in priority order.  usage: resume_queue.sh lane1|lane2|lane3|lane4
cd /home/holetown/resource_aware_exploration
E=results/20261002_paper_completion; Q=$E/w6_queue; F="--folds-json $E/e1_strict/folds_lolo_ACD.json"
pooled() {  # $1 out-root  $2 dataset suffix ('' or _tiltreg)  extra args...
  local R=$1 S=$2; shift 2
  for V in drone front; do
    for M in Mz Momega; do $Q/job.sh $R/${V}_$M 20261002_paper_pair_${V}_ACD_r7$S $M "W6 E1 pooled A/C/D_r7$S" "$@"; done
    [ -z "$S" ] && $Q/job.sh $R/${V}_Mp_sim 20261002_paper_pair_${V}_ACD_r7_mpsim Mp_sim "W6 Mp_sim proxy pooled" "$@"
  done
}
case $1 in
lane1) pooled $E/e1_table1/ACD_r7_p15 "" ;;                                   # E1 (P) pooled
lane2) pooled $E/e1_strict/ACD_r7_lolo "" $F ;;                              # E1 (S) leave-one-location-out
lane3) for V in drone front; do for M in Mz Momega; do                       # tilt registration at Region A (H_mis)
         $Q/job.sh $E/e1_table1/regionA_p15_tiltreg/${V}_$M 20261002_paper_regA_pair_${V}_all_tiltreg $M "W6 E1 (P) Region A tiltreg"
       done; done
       pooled $E/e1_table1/ACD_r7_tiltreg_p15 _tiltreg ;;
lane4) for L in A C D_r7; do $E/e1_table1/w6_scripts/run_e1P_loc.sh $L > $E/e1_table1/w6_scripts/run_e1P_loc$L.log 2>&1; done
       pooled $E/e1_strict/ACD_r7_tiltreg_lolo _tiltreg $F ;;
esac
echo "LANE $1 ALL DONE $(date -u +%FT%TZ)"

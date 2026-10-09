#!/bin/bash
# Session-1 patch labels (real Jackal, asphalt). Offline; needs release field-outdoor-s1-20260926 extracted to
# datasets/field/20260926_jackal_outdoor_s1/ (clean_v1/tables, clean_v1/media). Next sessions: give --passes a
# passes.csv (pass,t_start,t_end,surface,direction; template passes_template.csv) and the session's own clean_v1 dir.
set -e
cd "$(dirname "$0")/../.."
PY=/home/holetown/ros2_env/bin/python3
D=${1:-datasets/field/20260926_jackal_outdoor_s1/clean_v1}
O=results/20260926_jackal_outdoor_s1_patches
OUT=$O/bag_checks_rerun.json SAMPLES=$O/samples_rerun $PY scripts/field/check_outdoor_tables.py $D/tables results/20260926_jackal_outdoor_s1/summary.json > $O/check_tables.log
$PY scripts/field/build_outdoor_patch_labels.py --tables $D/tables --passes results/20260926_jackal_outdoor_s1/summary.json \
  --frames $D/media/d435_color_frames.csv.gz --out $O
$PY scripts/field/compare_real_sim_labels.py --real $O/patches.csv \
  --sim datasets/20261003_gimbal_pair_drone_ACD datasets/20261002_paper_pair_drone_ACD_r7 --out $O

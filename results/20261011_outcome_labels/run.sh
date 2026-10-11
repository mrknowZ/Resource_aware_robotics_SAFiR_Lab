#!/bin/bash
# Outcome labels with LiDAR (d_min_m all-around, d_min_front_m ahead only, area_new_m2), same settings as the earlier labels.
cd /home/holetown/resource_aware_exploration; O=results/20261011_outcome_labels; F=datasets/field; PY=.venv-terrain/bin/python
idle(){ python3 -c "import json;d=json.load(open('$1'));print(' '.join(f\"{w['t0']}:{w['t1']}\" for w in d['idle_windows']))"; }
pas(){ python3 -c "import json;print(json.load(open('$1'))['passes'])"; }
run(){ $PY scripts/field/build_trajectory_labels.py --tables $2 --passes $3 --idle $(idle $4) --session $1 --out $O/$1 \
  --lidar-index $5/lidar_index.csv --lidar-npz $5/lidar_npz --smooth-sigma-points 0.5 $6 > $O/$1.log 2>&1; echo "$1 exit $?"; }
M1=results/20261011_independent_sites/labels/s1_meta.json; M2=results/20261011_independent_sites/labels/s2_meta.json
M3=results/20261008_jackal_s3_drone_patches/labels_smooth05/s3r1_meta.json; M4=results/20261008_jackal_s3_drone_patches/labels_smooth05/s3r2_meta.json
run s1 $F/20260926_jackal_outdoor_s1/clean_v1/tables $(pas $M1) $M1 $F/20260926_jackal_outdoor_s1/clean_v1/media --all-motion &
run s2 $F/20261004_jackal_outdoor_s2/20261004T215917Z_j100_0751_s2_grass_gravel_clean_v1/tables $(pas $M2) $M2 $F/20261004_jackal_outdoor_s2/lidar --all-motion &
run s3r1 $F/20261007_jackal_outdoor_s3/20261007T212358Z_j100_0751_s3_clean_v1/tables $(pas $M3) $M3 $F/20261007_jackal_outdoor_s3/lidar_r1 "" &
run s3r2 $F/20261007_jackal_outdoor_s3/20261007T220054Z_j100_0751_s3_clean_v1/tables $(pas $M4) $M4 $F/20261007_jackal_outdoor_s3/lidar_r2 "" &
wait

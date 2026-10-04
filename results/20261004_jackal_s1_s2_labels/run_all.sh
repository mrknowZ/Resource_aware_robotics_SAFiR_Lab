#!/bin/bash
# Rebuild every output in this folder from the verified releases (see README/WORKLOG for download + checksums).
set -e; cd "$(dirname "$0")/../.."; PY=/home/holetown/ros2_env/bin/python3; O=results/20261004_jackal_s1_s2_labels
S1=datasets/field/20260926_jackal_outdoor_s1/clean_v1; S2=datasets/field/20261004_jackal_outdoor_s2
$PY scripts/field/build_trajectory_labels.py --tables $S1/tables --passes results/20260926_jackal_outdoor_s1/summary.json \
  --idle 1790445147.8:1790446308.1 1790446691.9:1790446959.4 1790447009.9:1790447420.9 1790447546.7:1790447686.1 \
  --session s1_asphalt --out $O --lidar-index $S1/media/lidar_index.csv --lidar-npz $S1/media/lidar_npz \
  --frames $S1/media/d435_color_frames.csv.gz --all-motion
$PY scripts/field/build_trajectory_labels.py --tables $S2/20261004T215917Z_j100_0751_s2_grass_gravel_clean_v1/tables \
  --passes experiments/20261004_jackal_outdoor_s2/passes.csv \
  --idle 1791151222.0:1791151413.0 1791151987.0:1791152088.0 1791152127.0:1791152212.0 \
  --session s2_grass --out $O --lidar-index $S2/lidar/lidar_index.csv --lidar-npz $S2/lidar/lidar_npz \
  --frames $S2/media/d435_color_frames.csv.gz --all-motion
$PY scripts/field/compare_sessions.py --a $O/s1_asphalt_segment_2p5m.csv --b $O/s2_grass_segment_2p5m.csv --out $O

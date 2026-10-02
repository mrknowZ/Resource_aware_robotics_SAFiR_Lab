#!/bin/bash
# Step 6 (R2): plan straight vs cost-map path on Track C (DINOv2 seed 0 map, as at Region A), obstacles from the
# survey depth (2.5 m inflation, the final Region A setting), fences from the 60 m survey photo as no-go lines.
cd /home/holetown/resource_aware_exploration
D=results/20261002_second_location
.venv-terrain/bin/python scripts/plan_drive_paths.py --costmap-dir $D/costmap/seed0/dinov2 \
  --frames $(ls $D/track_C/frames/trackC_*_20m.png) --out $D/plan_dinov2_s0 \
  --start 105 -85 --goal 138 -85 --distance-weight 0.1 --inflate 2.5 \
  --driven-area 105 136 -91 -79 --no-fence \
  --no-go -72.7 0.031 88 north --no-go -85 -1.875 95.2 south

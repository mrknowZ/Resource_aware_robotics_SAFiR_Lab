#!/bin/bash
# Step 6 (R2): plan straight vs cost-map path on Track D (DINOv2 seed 0 map, as at Region A), obstacles from the
# survey depth (2.5 m inflation, the final Region A setting), the purplish line from the 60 m survey photo as a no-go line.
cd /home/holetown/resource_aware_exploration
D=results/20261002_third_location
.venv-terrain/bin/python scripts/plan_drive_paths.py --costmap-dir $D/costmap/seed0/dinov2 \
  --frames $(ls $D/track_D/frames/trackD_*_20m.png) --out $D/plan_dinov2_s0 \
  --start 65 -290 --goal 98 -290 --distance-weight 0.1 --inflate 2.5 \
  --driven-area 65 96 -296 -284 --no-fence \
  --no-go -302.1 -0.1054 45 south

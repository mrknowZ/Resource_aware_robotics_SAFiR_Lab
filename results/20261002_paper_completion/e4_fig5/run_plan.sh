#!/bin/bash
# E4 (paper Fig. 5): plan on each metric's map of field E. Pre-registered (WORKLOG ~15:45): cost = the model's NORMALISED
# prediction [0, 1] (--normalise-cost), distance weight 0.1; baseline = shortest feasible path ('shortest': distance
# only, same obstacles/no-go/no-data). Obstacles from the 20 m frames' depth (2.5 m inflation, as at D); the field box is
# the driven area (blobs are roughness, not obstacles); the raised line (2.5-5.8 m pipe/wire, survey depth) = no-go:
# N = -292.8 - 0.278 E, south side. Output: plan_<metric>/.
cd /home/holetown/resource_aware_exploration
E=results/20261002_paper_completion/e4_fig5
for m in Mz Momega Mp_sim; do
  [ -d $E/plan_$m ] && continue
  .venv-terrain/bin/python scripts/plan_drive_paths.py --costmap-dir $E/costmap/$m/resnet18 \
    --frames $(ls $E/field_E/frames/fieldE_*_20m.png) --out $E/plan_$m \
    --start -3 -273 --goal 47 -273 --distance-weight 0.1 --inflate 2.5 --normalise-cost \
    --driven-area 0 44 -286 -269 --no-fence --no-go -292.8 -0.278 0 south
done

# LiDAR check of the explorer's discovered area (2026-10-18, SIMULATION, offline)

**Question:** the explorer counts discovered area with `World.visible_from` (2-D ray casting on
`results/20261015_explorer/world.npz`, 15 m, rays stop at tree cells). Does that match what the Husky's LiDAR saw?

**Data:** all 84 Lake_Showcase captures with LiDAR (`experiments/20261014_*_lk_*`, `experiments/20261015_*_ls_*`),
read-only. Truth = `trajectory_outcomes.lidar_scan_outcomes` (0.5 m cells holding a return within 15 m, the area label).
Model = union of `visible_from` at the vehicle cell of every scan. Compared on the surveyed region only.

| median over 84 drives | value |
|---|---|
| LiDAR area (surveyed region) | 926 m² |
| ray-cast area | 1329 m² |
| ray-cast / LiDAR | **1.46** (range in `summary.json`) |
| LiDAR cells inside ray-cast (recall) | 1.00 |
| ray-cast cells seen by LiDAR (precision) | 0.69 |
| LiDAR cells outside the survey (not comparable) | 10 % |

LiDAR coverage of ray-cast cells vs distance from the driven track (`by_distance.json`):
1.00 at 0–3 m, 0.91 at 5 m, 0.75 at 8 m, 0.61 at 10 m, 0.43 at 13 m, 0.27 at 14–15 m.

**Finding:** the ray cast never misses LiDAR area, but it over-counts by about 46 %, all of it at 5–15 m from the
track. The cause is not isolated: candidates are sparser LiDAR ground returns at range (16 channels) and terrain/vegetation
occlusion that a 2-D ray cast ignores. Consequence: the explorer's "new area" term and reported areas are optimistic;
ranking between frontiers may be less affected (same bias everywhere), not tested.
**Not changed:** the explorer code. Options: shorter effective range (≈ 10 m), or weight cells by the measured
coverage-vs-distance curve; either needs a re-run of the B1/B3/B4 missions.

Files: `check_area.py`, `by_distance.py` (run with `.venv-terrain/bin/python`), `per_drive.csv`, `summary.json`,
`by_distance.json`. CPU: small numpy job (minutes), no GPU path needed.

`rviz_slope_obstacles_path.jpg`: the new RViz layers (slope, trees, risk-gate-blocked land, chosen path), from
`rae explore --policy B4 --budget-kj 40 --area centre --offline --no-record` (run folder
`experiments/20261018_*_explore_B4_slope_view_offline/`).

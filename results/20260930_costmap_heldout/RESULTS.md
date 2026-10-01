# Cost maps and Dijkstra paths on the held-out track — 2026-09-30

**Question:** can the trained patch models build a roughness **map** of ground they never saw, as in the paper, and
does a planner on that map avoid the rough ground?

**Answer: yes, in simulation.** All 3 models × 3 seeds ranked the three strips correctly (smooth < gravel < rock) on
the re-arranged held-out track. The map error against the measured values is 0.19–0.27 vs 0.55 for the constant.
Dijkstra (with a distance weight of 0.5 or less) goes around the rock and gravel strips: its path is about 25 %
longer and crosses 0 m of rock and gravel, while the straight path crosses 8 m of each. **Not yet verified:** the
detour runs over ground outside the strips that no robot has driven, so its real roughness is unknown until the path
is driven in the simulator (next step).

## Method (paper Sec. III-D / IV-C)
- **Map input:** 6 nadir drone frames of the held-out track at 20 m (`results/20260926_test_track_heldout/frames/`,
  `heldout_N{19,29,39}_E{5,8}`), 1.83–1.88 cm/px, north-up. The 3 `_E11` frames were **not used**: their drone
  position equals the `_E8` frames' (see the metadata `drone_husky_frame_ned`), so they are duplicates, not a third column.
- **Frame → world:** flat-ground nadir homography from each frame's drone position, yaw and m/px
  (`ml/costmap/costmap.py: nadir_world_to_pixel`), checked by eye: sample patches in `seed0/*/patch_examples/` show big
  stones inside the rock strip, fine gravel inside the gravel strip, and bare dirt in the smooth strip.
- **Patches:** 5 m, 64 px, cut with the training function `aligned_patch`. Centres on a 1 m grid (807 centres), every
  frame that fully contains the patch is used, facing north and facing south (training drove both ways), 3886 patches.
  Centres within 5 m of the parked Husky were skipped (74), as in training (`min_robot_clearance_m`).
- **Models:** the transfer checkpoints (trained on the seed-0 track runs 01–12 only):
  `results/20260926_positive_control_eval/T_transfer_seed0_to_heldout/fold_0_seed0_to_heldout/{resnet18,dinov2,dinov3}_s{0,1,2}_tr/best.pt`.
- **Map:** each 0.25 m cell = mean of all patch predictions whose 5 m footprint covers it.
- **Planner:** 8-connected Dijkstra, edge cost = length × (w + mean predicted Mz of the two cells), w = distance weight.
  Start (E 8, N 9) south of the track, goal (E 8, N 49) north of it.
- **Truth:** the median measured Mz of the held-out dataset's patches on each strip
  (`datasets/20260926_positive_control_heldout_wingates_clean`, `surface_labels.json`): smooth 0.004, fine gravel 0.718,
  coarse rock 1.292. Truth exists only on the strips.
- **Commands:** `run.sh` (maps, plans, scores), `make_figures.py` (figures, `interior_scores.json`). Git commit at start
  8ca40c3 plus the new, uncommitted `ml/costmap/` and `scripts/build_costmap.py`. Simulator not running; GPU otherwise idle.

## Results

![cost maps](costmaps_heldout.png)

**Map vs measured** (mean predicted Mz on all cells of each strip; seed 0 / 1 / 2):

| Model | Smooth (0.004) | Fine gravel (0.718) | Coarse rock (1.292) | Map RMSE vs measured (constant 0.552) | Order correct |
|---|---|---|---|---|---|
| ResNet18 | 0.12 / 0.14 / 0.13 | 0.82 / 0.77 / 0.71 | 0.94 / 0.91 / 1.02 | 0.266 / 0.273 / 0.219 | 3/3 |
| DINOv2 | 0.17 / 0.16 / 0.17 | 0.60 / 0.60 / 0.61 | 1.21 / 1.24 / 1.22 | 0.198 / 0.188 / 0.199 | 3/3 |
| DINOv3 | 0.25 / 0.24 / 0.24 | 0.65 / 0.66 / 0.67 | 1.15 / 1.17 / 1.15 | 0.223 / 0.217 / 0.218 | 3/3 |

Strip **interiors** (cells ≥ 2.5 m from the strip edge, so no 5 m footprint reaches a neighbour; mean of 3 seeds):
ResNet18 0.078 / 0.937 / 1.152, DINOv2 0.143 / 0.697 / 1.480, DINOv3 0.216 / 0.768 / 1.395
(`interior_scores.json`, `map_vs_measured.png`). So the smooth strip's excess is partly edge blur from the 5 m
footprint and partly the models themselves (DINOv3 most).

**Paths** (same for every seed within ±0.6 m):

| Path | Length | On rock | On gravel | Measured Mz × m on the strips |
|---|---|---|---|---|
| Straight line | 40.0 m | 8.0 m | 8.0 m | 16.1 |
| Dijkstra, w = 0.02 / 0.1 | 49.5–50.6 m | 0 | 0 | 0.00–0.02 |
| Dijkstra, w = 0.5 | 47.2–48.6 m | 0 | 0 | 0.00–0.02 |
| Dijkstra, w = 2 | 40.0 m (= straight) | 8.0 m | 8.0 m | 16.1 |

With w = 2 the distance term dominates and the planner takes the straight line; w controls the trade-off between
path length and roughness, as expected. ResNet18 and DINOv2 paths cross 2.7–5.7 m of the smooth strip; DINOv3's avoid it
entirely (it predicts smooth highest).

## Sanity checks
- North-facing and south-facing predictions of the same patch agree (correlation 0.93–0.96, mean difference
  0.07–0.10), so heading does not drive the map.
- The map is not uniform: 3 clearly separated strip levels, and the constant's error is 2–3× the map's.
- The ground outside the strips gets 0.30–0.34 (between smooth and gravel): bushes, logs and tree shadows. It is the
  same landscape as the smooth strip (which has no added objects), so it is probably smooth to drive, but **this is not
  measured**.

## Limits
- Simulation only, on props we placed. Nothing here is evidence about real terrain.
- The map error is per cell against one median per strip. Cells are spatially correlated, so there are no confidence
  intervals, and the numbers are not comparable with the patch-level RMSE of `results/20260926_positive_control_eval/`.
- The planned detour has not been driven. Its value is unverified until the Husky drives it and the IMU is measured.
- One start/goal pair; only the three strips have truth.

## Next
1. Drive the straight line and the planned path (w = 0.1) in the simulator on the held-out track and compare the
   measured Mz along each (the paper's final test).
2. Build the BEV branch (Husky front camera) to compare drone vs ground camera.

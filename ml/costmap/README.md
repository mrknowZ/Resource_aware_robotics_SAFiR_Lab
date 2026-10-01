# ml/costmap — terrain cost maps and a Dijkstra planner

Turns patch predictions into a map and plans over it, following Fortin et al. (arXiv 2409.18253, Sec. III-D/IV-C):
overlapping patches are predicted, each map cell takes the mean of every prediction whose footprint covers it, and
Dijkstra plans on the result.

| File | What it does |
|---|---|
| `costmap.py` | `nadir_world_to_pixel` (flat-ground homography for a nadir frame: centre, yaw, m/px), `ground_footprint`, `patch_inside`, `Grid`, `fuse_footprints` (overlap averaging), `dijkstra` (8-connected; edge = length × (w + mean cell cost); NaN impassable), `straight_path`, `path_profile`, `path_label_fractions` |
| `costmap.py` (obstacles, 2026-10-01) | `depth_heights` (nadir DepthPlanar → world E,N, height above the local ground: quadratic fit + 8 m grey-scale opening, and surface steepness), `obstacle_cells` (tall > 1 m, or > 0.4 m and steeper than 45°), `combine_frames` (all frames that see a cell must agree: image-edge artefacts appear in one frame only), `inflate` |
| `test_costmap.py` | 14 tests on hand-built maps and synthetic depth images with known answers, including that `aligned_patch` reads the right ground through the homography, slopes and wide mounds are not obstacles, and yaw places points correctly |

- **Frame:** x = East, y = North (m), as in `ml/aerial_features/pipeline.aligned_patch`; map row 0 = south.
- **No model code here.** The caller supplies predictions; `scripts/build_costmap.py` loads the trained checkpoints.
- **Status:** current (2026-09-30). Pure numpy, any interpreter.
- **Tests:** `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -m pytest ml/costmap/test_costmap.py -q` (run from the repo root).
- **First use:** `results/20260930_costmap_heldout/`; obstacles and drive plans: `results/20260930_costmap_drive_test/`.
- **Edge limit:** within ~4 m (half the ground window) of a depth image's edge, a slope can leave up to ~0.5 m of false height; that is why the obstacle rule needs > 1 m or steep sides.

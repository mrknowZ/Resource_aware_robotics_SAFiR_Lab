# ml/costmap — terrain cost maps and a Dijkstra planner

Turns patch predictions into a map and plans over it, following Fortin et al. (arXiv 2409.18253, Sec. III-D/IV-C):
overlapping patches are predicted, each map cell takes the mean of every prediction whose footprint covers it, and
Dijkstra plans on the result.

| File | What it does |
|---|---|
| `costmap.py` | `nadir_world_to_pixel` (flat-ground homography for a nadir frame: centre, yaw, m/px), `ground_footprint`, `patch_inside`, `Grid`, `fuse_footprints` (overlap averaging), `dijkstra` (8-connected; edge = length × (w + mean cell cost); NaN impassable), `straight_path`, `path_profile`, `path_label_fractions` |
| `test_costmap.py` | 9 tests on hand-built maps with known answers, including that `aligned_patch` reads the right ground through the homography |

- **Frame:** x = East, y = North (m), as in `ml/aerial_features/pipeline.aligned_patch`; map row 0 = south.
- **No model code here.** The caller supplies predictions; `scripts/build_costmap.py` loads the trained checkpoints.
- **Status:** current (2026-09-30). Pure numpy, any interpreter.
- **Tests:** `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -m pytest ml/costmap/test_costmap.py -q` (run from the repo root).
- **First use:** `results/20260930_costmap_heldout/`.

# Map built while driving: step 1, offline replay (2026-10-19, SIMULATION)

**Goal (user):** like Nav2, the robot builds its own map while moving, so it knows how much area it has really covered,
instead of the explorer's ray-cast estimate on the drone map (which over-counts ~46 %, `results/20261018_lidar_area_check/`).

**What:** `ml/exploration/live_map.py`, a Nav2-style occupancy grid (0.5 m; −1 unknown, 0 seen ground, 100 obstacle;
ground height per cell) filled scan by scan from the Husky LiDAR. Covered area = seen cells, the same definition as the
LiDAR area label.

**Check:** `replay.py` on the 16 Lake drives at 0.7 m/s (`experiments/2026101[45]_*_l[ks]_*_v070_r101_capture`):
the live map gives **exactly the same cells as the label on all 16** (`replay.json`, `same_cells: true`).
`map_growth.png`: the map at 10, 20, 41 s and the coverage curve of one drive.

**Limit found:** the map is bounded by the drone survey; 0–131 m² per drive that the LiDAR saw beyond it is dropped
(`label_outside_map_m2`). Next: let the map extend past the survey.

## Step 2: the explorer uses the LiDAR map while driving (2026-10-19)

**Change:** `scripts/explore_live.py --map lidar` (default when driving; `--offline` keeps the ray cast): a read-only
start scan (`scripts/lidar_snapshot.py`), LiDAR logged on every leg (`--lidar-hz 10`), each leg's scans added to the
map (`LiveMap.integrate_capture`), frontiers and area from that map, map 30 m past the survey edge, published to RViz
as a Nav2-style `nav_msgs/OccupancyGrid` on `/explore/live_map`, saved per run as `live_map.npz`. Predicted new area
(drone map, view from the goal) is logged against the LiDAR-measured gain per leg.

**Test mission** (SIMULATION, B4, 40 kJ, east start, 5 legs, learning off):
`experiments/20261019_155148_explore_B4_lidarmap_test/`; figure `mission_lidarmap_test.png`.

| Leg | New area predicted / measured (m²) | Time error | Energy error (modelled) |
|---|---|---|---|
| 1 | 445 / 523 | +10 % | +15 % |
| 2 | 387 / 533 | −3 % | +28 % |
| 3 | 308 / 344 | 0 % | +25 % |
| 4 | 280 / 299 | +1 % | +3 % |
| 5 | 263 / 359 | +1 % | +17 % |

Area seen by the LiDAR 131 → 2257 m²; returned home (1.0 m), 17.7 kJ of 40, no water. The measured gain is above the
prediction on every leg: the LiDAR also maps along the path, the prediction counts only the view from the goal.
One mission, one start: a check that it works, not a comparison. Next (step 3): ray cast vs LiDAR map, same starts.

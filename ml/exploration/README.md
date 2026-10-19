# Exploration core (simulation)

| File | Responsibility |
|---|---|
| `world.py` | Survey grid, static water/slope/obstacle gate, ray-cast visibility approximation |
| `frontier.py` | Cluster known traversable cells adjacent to unknown space |
| `planner.py` | Grid paths and predicted trajectory outcomes |
| `explorer.py` | B1/B3/B4 candidate selection and offline missions |
| `online.py` | Per-surface corrections from driven simulated legs |
| `live_map.py` | Map built while driving: Nav2-style occupancy grid from LiDAR scans; used by `explore_live.py --map lidar` (default when driving) |
| `input_sheet.py` | Explanatory explorer inputs for the RViz view |
| `tests/` | Offline fixture tests |

Entry point: `rae explore` / `scripts/explore_live.py`. Captures: `experiments/`; reports: `results/`; saved models: `models/online_explorer/`. This is not a ROS package or a field-validated Jackal explorer. Energy is modelled. Discovered area is the LiDAR map when driving the simulator; offline runs use the ray cast. `decide()` currently omits the defined compute weight from its score; degraded modes and full B0–B4 validation remain open.

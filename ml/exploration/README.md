# Exploration core (simulation)

| File | Responsibility |
|---|---|
| `world.py` | Survey grid, static water/slope/obstacle gate, ray-cast visibility approximation |
| `frontier.py` | Cluster known traversable cells adjacent to unknown space |
| `planner.py` | Grid paths and predicted trajectory outcomes |
| `explorer.py` | B1/B3/B4 candidate selection and offline missions |
| `online.py` | Per-surface corrections from driven simulated legs |
| `input_sheet.py` | Explanatory explorer inputs for the RViz view |
| `tests/` | Offline fixture tests |

Entry point: `rae explore` / `scripts/explore_live.py`. Captures: `experiments/`; reports: `results/`; saved models: `models/online_explorer/`. This is not a ROS package or a field-validated Jackal explorer. Energy is modelled. Visibility is ray-cast, not live LiDAR map integration. `decide()` currently omits the defined compute weight from its score; degraded modes and full B0–B4 validation remain open.

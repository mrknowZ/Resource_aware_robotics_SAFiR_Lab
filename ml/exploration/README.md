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

How `planner.path_outcomes` covers the 5 outputs of D-018 (`../../docs/field/PAPER_INPUTS_OUTPUTS.md`):
- time = length / v_ref;
- energy = modelled battery energy from slope and surface; B4 keeps the remaining allowance for go + return + reserve;
- discovered area = ray cast from the goal waypoint (`explorer.py`); the LiDAR map counts it along the path;
- traversability = per-surface IMU vibration table × length; Δv is not predicted;
- risk = map proxies (clearance to tree/water cells, height-map slope ≤ 15°), used as a hard gate, not LiDAR or gyro
  predictions.

Entry point: `rae explore` / `scripts/explore_live.py`. Captures: `experiments/`; reports: `results/`; saved models: `models/online_explorer/`. This is not a ROS package or a field-validated Jackal explorer. Energy is modelled. Discovered area is the LiDAR map when driving the simulator; offline runs use the ray cast. Compute is a run-level log, not a U(f) term (D-018), so `decide()` does not score it; degraded modes and full B0–B4 validation remain open.

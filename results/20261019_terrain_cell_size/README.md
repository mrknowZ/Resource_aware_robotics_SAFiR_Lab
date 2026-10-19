# Terrain cell size for the 3D RViz view (2026-10-19, SIMULATION, offline replay)

**Question (user):** the 3D terrain cells (0.4 m) look too big; can they be smaller and smoother?

**Method:** replay of recorded Lake_Showcase LiDAR (`experiments/20261014_214210_lk_L1_v070_r101_capture`, Husky
at 0.7 m/s) through `terrain_geometry.core.estimate`, with the live buffer, and with the robot standing still (one
scan repeated). Coverage = observed cells within 10 m of the robot. `compare.py` → `coverage.json`, `cells.png`;
`buffer.py` → `buffer.json`.

| buffer | 0.4 m (default) | 0.25 m | 0.2 m |
|---|---|---|---|
| 2 s (20 scans), driving | 71 % | 56 % | 47 % |
| 6 s (60 scans), driving | 83 % | **74 %** | 68 % |
| standing still | 26 % | — | 11 % |

**Finding:** smaller cells catch fewer LiDAR returns each (16 beams, ring spacing grows with distance), so with
the same history they leave more holes. Standing still, every size shows only rings: that is the sensor, not
the cell size. 0.25 m with 6 s history beats today's 0.4 m / 2 s coverage with 2.5× smaller cells.

**Change (display preset only):** `rae rviz start --height` now uses `config/terrain_3d.yaml` (0.25 m, 6 s,
updates every 2 s; estimate + mesh ≈ 1.3 s per update). Default `rae rviz start` and its cost map unchanged.
Also added `surface_mesh(subdiv=k)` (display-only bilinear smoothing, vectorised); not used by default because
building the ROS message for 4×4 took ≈ 1.9 s per update and starved the mapper ("stale tracking transform").
Holes are never filled.

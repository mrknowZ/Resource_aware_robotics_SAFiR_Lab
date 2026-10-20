# Grid

> God node · 46 connections · [/home/holetown/resource_aware_exploration/ml/costmap/costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L141)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as Grid
    participant P1 as Predictor
    participant P2 as run()
    participant P3 as str
    participant P4 as path
    participant P5 as ValueError
    participant P6 as .save()
    participant P7 as sha256()
    participant P8 as grid()
    participant P9 as dijkstra()
    participant P10 as aligned_patch()
    participant P11 as .cell_of()
    participant P12 as path_profile()
    participant P13 as load_frames()
    participant P14 as surface_map()
    participant P15 as fuse_footprints()
    participant P16 as path_label_fractions()
    participant P17 as .xy_of()
    participant P18 as straight_path()
    participant P19 as patch_inside()
    participant P20 as truth_medians()
    participant P21 as ground_footprint()
    participant P22 as main()
    participant P23 as main()
    participant P24 as main()
    participant P25 as test_final_checkpoint_roundtrip_through_build_costmap()
    participant P26 as HeightMap
    participant P27 as RaycastGeometry
    participant P28 as LidarModel
    participant P29 as Synthetic safety fixtures only; no robot, simulator or research outputs.
    participant P30 as Unit tests for ml/costmap/costmap.py on hand-built maps with known answers.  Run
    participant P31 as Every ~spacing_m along a cell path, plus the last cell; returns [[E, N], ...].
    participant P32 as World (E, N) and ground elevation (m, up, Husky-frame origin) of every valid dep
    participant P33 as Rebuild every layer for one cost map. settings: the plan_drive_paths settings di
    participant P34 as Adapter to ml/trajectory/geometry.py (Agent A, 2026-10-06; in progress, NOT vali
    participant P35 as raycast' = Agent A's ml/trajectory/geometry.py via RaycastGeometry; 'standin' =
    participant P36 as Cost of a cell path under the existing planner's edge cost: step * (distance_wei
    participant P37 as Loads one trained checkpoint and predicts de-normalized labels for 64 px patches
    participant P38 as Checkpoint from scripts/paper_final_train.py (paper protocol, W6 2026-10-02): si
    participant P39 as Even-odd ray test of grid points (gy = N, gx = E) against polygon [[n, e], ...].
    participant P40 as Unit tests for ml/costmap/multiobjective.py.  All maps here are FIXTURES: small
    participant P41 as Explicit synthetic physical evidence; never fill missing layers in real data.
    participant P42 as Planar depth of a nadir camera at (0,0), yaw 0, over ground whose height is heig
    participant P43 as Smooth bump: the ray solver in _nadir_depth converges on it (a vertical-walled b
    participant P44 as Geometric predictors of the trajectory-outcome model (no learning).  Plan: docs/
    participant P45 as A spinning multi-channel LiDAR: channels evenly spaced in elevation, n_azimuth s
    participant P46 as Unit beam directions in the sensor frame (x forward, y right, z down), shape (n_
    participant P47 as Raster of the drone survey. surface = top surface (terrain + objects), ground =
    participant P48 as Row/col of world points and whether they are inside the grid.
    participant P49 as Values of 'surface' or 'ground' at world points (NaN outside the grid).
    participant P50 as World (E, N) of obstacle cell centres, shape (k, 2).
    participant P51 as Fill NaN cells that have at least min_neighbours valid 8-neighbours with their m
    participant P52 as Height and obstacle map from nadir DepthPlanar frames.      frames: [(depth (H,
    participant P53 as AirSim quaternion (w, x, y, z), body FRD -> world NED rotation matrix.
    participant P54 as Body FRD -> world NED for ZYX Euler angles (yaw clockwise from north, pitch nose
    participant P55 as Ray-march every beam of one scan over hmap.surface.      sensor_en_up: sensor po
    participant P56 as Per-scan labels with the definition of results/20261001_step2_brake_logging/lida
    participant P57 as 0.5 m area cells whose centre lies on a known height-map cell (the region where
    participant P58 as Poses every step_m along a polyline: arrays E, N, yaw_ned (heading of the local
    participant P59 as Plane fitted to the drone ground in a corridor of half_width_m around the polyli
    participant P60 as Horizontal distance (m) from each point to the nearest obstacle cell centre (inf
    participant P61 as Geometric outcomes along one path.      poses: dict with arrays e, n, yaw (NED),
    participant P62 as Measured labels from a logged drive (same definitions as lidar_check.py).      s
    participant P63 as Per 2.5 m segment of arc length s: new area (m2) and minimum d over the rows in
    P0->>+ P1: uses
    P1-->>- P0: return
    P1->>+ P0: uses
    P0-->>- P1: return
    P1->>+ P2: calls
    P2-->>- P1: return
    P2->>+ P3: calls
    P3-->>- P2: return
    P2->>+ P4: calls
    P4-->>- P2: return
    P2->>+ P5: calls
    P5-->>- P2: return
    P2->>+ P6: calls
    P6-->>- P2: return
    P2->>+ P7: calls
    P7-->>- P2: return
    P2->>+ P8: calls
    P8-->>- P2: return
    P2->>+ P9: calls
    P9-->>- P2: return
    P2->>+ P1: calls
    P1-->>- P2: return
    P2->>+ P10: calls
    P10-->>- P2: return
    P2->>+ P11: calls
    P11-->>- P2: return
    P2->>+ P12: calls
    P12-->>- P2: return
    P2->>+ P13: calls
    P13-->>- P2: return
    P2->>+ P14: calls
    P14-->>- P2: return
    P2->>+ P15: calls
    P15-->>- P2: return
    P2->>+ P16: calls
    P16-->>- P2: return
    P2->>+ P17: calls
    P17-->>- P2: return
    P2->>+ P18: calls
    P18-->>- P2: return
    P2->>+ P19: calls
    P19-->>- P2: return
    P2->>+ P20: calls
    P20-->>- P2: return
    P2->>+ P21: calls
    P21-->>- P2: return
    P2->>+ P22: calls
    P22-->>- P2: return
    P1->>+ P23: calls
    P23-->>- P1: return
    P1->>+ P24: calls
    P24-->>- P1: return
    P1->>+ P25: calls
    P25-->>- P1: return
    P0->>+ P26: uses
    P26-->>- P0: return
    P0->>+ P27: uses
    P27-->>- P0: return
    P0->>+ P28: uses
    P28-->>- P0: return
    P0->>+ P29: uses
    P29-->>- P0: return
    P0->>+ P30: uses
    P30-->>- P0: return
    P0->>+ P31: uses
    P31-->>- P0: return
    P0->>+ P32: uses
    P32-->>- P0: return
    P0->>+ P33: uses
    P33-->>- P0: return
    P0->>+ P34: uses
    P34-->>- P0: return
    P0->>+ P35: uses
    P35-->>- P0: return
    P0->>+ P36: uses
    P36-->>- P0: return
    P0->>+ P37: uses
    P37-->>- P0: return
    P0->>+ P38: uses
    P38-->>- P0: return
    P0->>+ P39: uses
    P39-->>- P0: return
    P0->>+ P40: uses
    P40-->>- P0: return
    P0->>+ P41: uses
    P41-->>- P0: return
    P0->>+ P42: uses
    P42-->>- P0: return
    P0->>+ P43: uses
    P43-->>- P0: return
    P0->>+ P44: uses
    P44-->>- P0: return
    P0->>+ P45: uses
    P45-->>- P0: return
    P0->>+ P46: uses
    P46-->>- P0: return
    P0->>+ P47: uses
    P47-->>- P0: return
    P0->>+ P48: uses
    P48-->>- P0: return
    P0->>+ P49: uses
    P49-->>- P0: return
    P0->>+ P50: uses
    P50-->>- P0: return
    P0->>+ P51: uses
    P51-->>- P0: return
    P0->>+ P52: uses
    P52-->>- P0: return
    P0->>+ P53: uses
    P53-->>- P0: return
    P0->>+ P54: uses
    P54-->>- P0: return
    P0->>+ P55: uses
    P55-->>- P0: return
    P0->>+ P56: uses
    P56-->>- P0: return
    P0->>+ P57: uses
    P57-->>- P0: return
    P0->>+ P58: uses
    P58-->>- P0: return
    P0->>+ P59: uses
    P59-->>- P0: return
    P0->>+ P60: uses
    P60-->>- P0: return
    P0->>+ P61: uses
    P61-->>- P0: return
    P0->>+ P62: uses
    P62-->>- P0: return
    P0->>+ P63: uses
    P63-->>- P0: return
```

## Connections by Relation

### contains
- [[costmap.py]] `EXTRACTED`

### method
- [[.cell_of()]] `EXTRACTED`
- [[.centres()]] `EXTRACTED`
- [[.xy_of()]] `EXTRACTED`
- [[.extent()]] `EXTRACTED`
- [[.__init__()]] `EXTRACTED`

### rationale_for
- [[Regular map grid: cell (r, c) has centre (x0 + (c+0.5)*cell, y0 + (r+0.5)*cell).]] `EXTRACTED`

### uses
- [[Predictor]] `INFERRED`
- [[HeightMap]] `INFERRED`
- [[RaycastGeometry]] `INFERRED`
- [[LidarModel]] `INFERRED`
- [[Synthetic safety fixtures only; no robot, simulator or research outputs.]] `INFERRED`
- [[Unit tests for ml/costmap/costmap.py on hand-built maps with known answers.  Run]] `INFERRED`
- [[Every ~spacing_m along a cell path, plus the last cell; returns [[E, N], ...].]] `INFERRED`
- [[World (E, N) and ground elevation (m, up, Husky-frame origin) of every valid dep]] `INFERRED`
- [[Rebuild every layer for one cost map. settings: the plan_drive_paths settings di]] `INFERRED`
- [[Adapter to ml/trajectory/geometry.py (Agent A, 2026-10-06; in progress, NOT vali]] `INFERRED`
- [[raycast' = Agent A's ml/trajectory/geometry.py via RaycastGeometry; 'standin' =]] `INFERRED`
- [[Cost of a cell path under the existing planner's edge cost: step * (distance_wei]] `INFERRED`
- [[Loads one trained checkpoint and predicts de-normalized labels for 64 px patches]] `INFERRED`
- [[Checkpoint from scripts/paper_final_train.py (paper protocol, W6 2026-10-02): si]] `INFERRED`
- [[Even-odd ray test of grid points (gy = N, gx = E) against polygon [[n, e], ...].]] `INFERRED`
- [[Unit tests for ml/costmap/multiobjective.py.  All maps here are FIXTURES: small]] `INFERRED`
- [[Explicit synthetic physical evidence; never fill missing layers in real data.]] `INFERRED`
- [[Planar depth of a nadir camera at (0,0), yaw 0, over ground whose height is heig]] `INFERRED`
- [[Smooth bump: the ray solver in _nadir_depth converges on it (a vertical-walled b]] `INFERRED`
- [[Geometric predictors of the trajectory-outcome model (no learning).  Plan: docs/]] `INFERRED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*

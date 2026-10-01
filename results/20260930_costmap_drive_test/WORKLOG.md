# Work log — drive test of the cost-map paths (simulation)

Step-by-step record of this task, as the user asked (2026-09-30: "keep record of everything, record every step").
Each entry: what was done, why, what was found, evidence. Times are UTC. Newest entry at the bottom.

**Goal:** drive the straight path and the Dijkstra path from `results/20260930_costmap_heldout/` on the held-out
track in the simulator, and measure the real vibration (Mz) along each. This tests whether the planned detour is
really smoother, which the cost map alone cannot show.

**Starting point:** commit 7fef985 (cost maps + Dijkstra, `results/20260930_costmap_heldout/RESULTS.md`).

---

### Step 0 — plan agreed (2026-09-30)
- The user approved: write the drive script first and test it offline, then start the simulator.
- Plan: (1) path-following drive, (2) start the simulator on RA01 and rebuild the held-out track (seed 1),
  (3) drive straight × 3 and planned × 3, (4) compute Mz along each drive, (5) RESULTS.md.

### Step 1 — read the existing capture code (2026-10-01 00:10)
- **Read:** `scripts/tt_capture_run.py` (places the Husky, then calls `rae capture` = `drive_straight_capture.py`)
  and `scripts/drive_straight_capture.py` (heading hold + closed-loop speed, drone on station at 20 m, IMU logger in its
  own process on the simulator clock, stuck detection, metadata).
- **Decision:** do not copy the script. Add a `--waypoints` option to `drive_straight_capture.py`, so steering
  follows a path instead of one heading. Everything else (drone, IMU logger, clock, gates, metadata) is reused
  unchanged, so captures stay comparable with the earlier rock-track runs.

### Step 2 — obstacles the cost map does not know about (2026-10-01 00:15)
- **Fence:** `scripts/build_test_track.py:68` documents a roadside fence south of the track,
  N_f(E) = 7.5 − 0.8085 (E − 9.1), and lane starts must be ≥ N_f + 2.5 m. The cost-map start (E 8, N 9) is only
  0.6 m north of the fence (N_f(8) = 8.39). **The start must move** (≥ N 10.9 at E 8).
- **Trees:** the planned detours pass E 16–20, N 20–35, where the drone view shows tree canopy. The roughness map has
  no obstacle layer (neither has the paper's), so the planner can route through solid objects.
- **Collision grid:** `results/20260926_test_track_heldout/ground_grid_collision.npz` covers only the track
  (E 0.5–15.5, N 13–44.5), not the detour, so it cannot answer the tree question.
- **Depth:** every survey frame has a `.depth.npy` (DepthPlanar, 256 × 144). Values 12.7–21.6 m with the ground at
  ≈ 20.6 m, so objects up to ≈ 8 m tall (trees) are visible in it. The settings file defines capture settings only for
  the Scene image (1280 × 1280, 60°), so the depth image uses the AirSim default (assumed 90° horizontal FOV;
  **to be verified** by checking that the depth objects line up with the trees in the photo).
- **Plan:** add an obstacle mask (depth height above ground, plus the fence) before planning the drive paths.

### Step 3 — depth image alignment verified (2026-10-01 00:25)
- **Check:** for `heldout_N29_E8_20m`, depth pixels more than 1 m above the median ground were projected into the photo
  assuming a 90° depth FOV (same camera centre, angular mapping). Figure: `depth_alignment_check.png`.
- **Found:** the tall points fall on the tree canopy at the photo's right edge, not on its shadow, so the 90°
  assumption holds. The depth image is wider than the photo (±20.6 m east-west, ±11.6 m north-south at 20.6 m).
- **Also found:** the ground is not flat: one side of the frame is about 1 m lower. A single ground height would mark
  slopes as obstacles, so the ground will be fitted as a smooth (quadratic) surface, excluding raised points.

### Step 4 — obstacle layer from depth: first two versions failed on slopes (2026-10-01 00:30–00:50)
- **Code added (uncommitted):** `ml/costmap/costmap.py` `depth_heights` (depth → world E,N + height above ground) and
  `obstacle_mask` (raised cells, grown by a safety radius); `scripts/plan_drive_paths.py` (blocks obstacles, the fence
  zone and unmapped cells, plans Dijkstra on the DINOv2 seed-0 map, writes waypoints). Tests in
  `ml/costmap/test_costmap.py`.
- **Version 1 (one quadratic ground surface, obstacle > 0.5 m):** the chosen start (E 9, N 11.5) came out blocked.
  Heights of 0.3–0.7 m covered a wide area south of the track. A quadratic surface cannot follow local terrain.
- **Version 2 (plus a grey-scale opening over 8 m, which keeps relief wider than 8 m as ground):** still blocked.
  The photo shows plain dirt at the start (`start_area_heights.png`). **Cause:** the start lies within 4 m of the
  south edge of the N19 frames, where the ground rises toward the road. At an image edge the filter cannot see lower
  ground beyond the edge, so a slope there leaves up to ~0.5 m of false height. No other frame covers that area.
- **Test fixes on the way (my test errors, not code errors):** a box-shaped test object made the synthetic ray solver
  oscillate at vertical walls (replaced by a smooth bump); a test mound as narrow as the 8 m window is correctly
  *not* fully removed by the opening (test mound widened to σ = 6 m).
- **Decision (version 3):** an obstacle must be either *tall* (> 1.0 m: trees, the parked Husky, big bushes; edge
  errors stay below that) or *sharp* (> 0.4 m and steeper than 45°: bushes, logs, posts; slopes are not steep).
  Where frames overlap, all frames that see a cell must agree. The track itself (E 2–14, N 15–43) is exempt,
  because every lane there was driven in the earlier runs (`results/20260926_test_track_heldout/captures.md`);
  otherwise the rocks could become "obstacles" and the detour would come from the obstacle layer instead of the
  roughness map.

### Step 5 — obstacle rules v3 and the drive plan (2026-10-01 01:00)
- **Code:** `depth_heights` now also returns surface steepness; new `obstacle_cells` (tall > 1.0 m, or > 0.4 m and
  steeper than 45°), `combine_frames` (all frames that see a cell must agree), `inflate`. 14 tests pass
  (`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -m pytest ml/costmap/test_costmap.py`). `plan_drive_paths.py` uses them
  and exempts the driven track area.
- **Result:** obstacles match the photos: tree groups north of N 46 and at E 18–20 / N 24–34, fallen logs at
  E 16–20 / N 12–22, and the Husky parked at the survey spot (E 6, N 12.8). The start is free; the straight line
  crosses no obstacle.
- **First plan** (goal N 46.5) kept in `attempts/plan_dinov2_s0_goalN46.5/`: the goal sat on the edge of the
  northern tree zone's safety margin, so the goal was moved to **(E 9, N 45)**.
- **Final plan** (`plan_dinov2_s0/drive_plan.json`, `drive_plan.png`; DINOv2 seed-0 map, w = 0.1, inflate 1.5 m,
  start (E 9, N 11.5), 2.5 m north of the fence zone):

  | Path | Length | On rock / gravel | Predicted Mz × m | Obstacle / fence / unmapped cells crossed |
  |---|---|---|---|---|
  | straight (lane E 9) | 33.5 m | 8.0 / 8.0 m | 20.9 | 0 / 0 / 0 |
  | planned | 42.2 m (+26 %) | 0 / 0 m (5.7 m on the smooth strip, 36.5 m outside the track) | 11.9 | 0 / 0 / 0 |

- **Why DINOv2 seed 0:** lowest map error of the three models in every seed (`results/20260930_costmap_heldout/`).
  One map is enough for a first drive test; the other models' paths are similar (same RESULTS.md).

### Step 6 — path following added to the capture scripts (2026-10-01 01:20)
- **New `scripts/path_follow.py`:** pure pursuit (steer toward the point 2 m ahead on the path, same proportional
  heading controller as the straight drives; progress never goes backwards; done when < 0.5 m of path is left).
  Tests `scripts/tests/test_path_follow.py` (4 pass): straight from a 0.5 m offset, an L-shape, a U-turn, bad input.
- **Offline check on the real plan** (unicycle model 0.9 m/s, yaw rate ≤ 1 rad/s): straight path max cross-track
  0.00 m; planned path max 0.28 m (mean 0.06 m), completes in ~45 s, and the robot centre never comes closer than
  **1.55 m** to a raw obstacle cell (it touches the 1.5 m safety margin at one bend, N 26.8–27.0, E 16.6).
- **`drive_straight_capture.py`:** new `--waypoints FILE --path-name NAME --lookahead 2`. Steering follows the path,
  the drive stops at the path end, `--max-distance` is ignored, and metadata.json gets a `path` block (file, name,
  length, completed, cross-track max/mean). Without `--waypoints` the script behaves exactly as before.
- **`tt_capture_run.py`:** new `--waypoints/--path-name` (place the Husky on the first waypoint facing along the
  path, call `rae capture` with the path; route.json records the path). Lane mode unchanged.
- **Smoke test with the simulator off:** the wrapper built
  `rae capture --heading 90 --distance 51.7 --agl 20 --tag cm_planned01 -- --throttle-ki 0.3 --waypoints … --path-name planned`
  and `rae` stopped with "no simulation is running". Nothing was moved or recorded.

### Step 7 — analysis script, and a speed-gate bug found before driving (2026-10-01 01:40)
- **New `scripts/analyze_drive_test.py`** (herculesvenv, offline): Mz in 3 m windows along the driven track with
  `check_capture.segment_stats` (same method as `rae check`), the region of each window, the cost map's prediction there,
  totals per drive; first and last window excluded. 3 m ≈ 3.3 s, longer than one 2.56 s Welch segment.
- **Tested on two existing held-out straight drives** (output in the session scratchpad, not kept):
  `tth_run01` (north, lane E 8) measured 20.4 Mz × m vs 18.5 predicted along its route; `tth_run06` (south, E 9)
  17.5 vs 15.1. Per region the measured values match `captures.md` (smooth 0.0035/0.006, rock 2.24/1.58).
- **Bug found by reading `run_route_session.check_run`:** the speed gate uses the straight-line distance from the
  first to the last pose. A curved path drive would read ~0.71 m/s against 0.9 and fail the 10 % gate.
  **Fix:** path drives use the distance along the track; straight drives unchanged (re-check of `tth_run01` still
  0.931 m/s, as recorded). **To verify on the first real path drive.** Logged in `docs/knowledge_base/capture.md`.
- Metadata note now says "Path following (pure pursuit)" in path mode.
- Docs: rows for `path_follow.py`, `tt_capture_run.py` (was missing from the index), `plan_drive_paths.py`,
  `analyze_drive_test.py` in `scripts/README.md`; `scripts/tests/README.md`; `ml/costmap/README.md`; knowledge-base
  entries in `capture.md` and `data_pipeline.md`.

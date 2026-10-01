# Work log — drive test of the cost-map paths (simulation)

Step-by-step record of this task, as the user asked (2026-09-30: "keep record of everything, record every step").
Each entry: what was done, why, what was found, evidence. Times are UTC. Newest entry at the bottom.

**Goal:** drive the straight path and the Dijkstra path from `results/20260930_costmap_heldout/` on the held-out
track in the simulator, and measure the real vibration (Mz) along each. This tests whether the planned detour is
really smoother, which the cost map alone cannot show.

**Starting point:** commit 2e9b248 (cost maps + Dijkstra, `results/20260930_costmap_heldout/RESULTS.md`).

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

### Step 8 — offline part committed (2026-10-01 01:50)
- Commit **48b8d22** (code, tests, plan, this log). 47 tests pass; Graphify refreshed (183 sources, CURRENT).
- **Nothing has been driven yet.** No simulator was started in this task so far.
- **Waiting for the user:** permission to start the simulator, and the rule that a capture starts only after the user
  confirms the Husky placement.
- **To do before the first drive:** rebuild the held-out track (seed 1) without overwriting
  `results/20260926_test_track_heldout/`, and check that the rebuilt object positions equal the recorded
  `layout_objects.json`; otherwise the map would not match the ground.

### Step 9 — simulator start (2026-10-01)
- The user approved starting the simulator ("ok lets start the simulation").
- Command: `tools/rae sim start --ue 54 --map /Game/RuralAustralia/Maps/RuralAustralia_Example_01` (standalone, -noraytracing
  default). Nothing was running before (`rae status`: no Unreal process).
- **READY** (output `experiments/20260930_212421_sim_start/`). Husky resting at (-1.63, 0.23), outside the track box.

### Step 10 — rebuild the held-out track (seed 1) into a new folder
- Command: `herculesvenv/bin/python scripts/build_test_track.py --seed 1 --order coarse_rock,fine_gravel,smooth
  --out results/20260930_costmap_drive_test/track_rebuild --ground-cache results/20260926_test_track_heldout/ground_grid_collision.npz`
  (same seed, order and ground grid as the recorded held-out track; a new folder so the record is not overwritten).
- **Result:** 2112 objects spawned (384 rock, 1728 gravel, 0 smooth), parked IMU 46.6 updates/s (≥ 33 OK). Every object
  record (asset, position, rotation, scale) is **identical** to `results/20260926_test_track_heldout/layout_objects.json`,
  and the strips equal the recorded `layout.json`. The ground matches the map.

### Step 11 — place the Husky for drive 1 (straight)
- `run_route_session.Rig.place(N 11.625, E 9.125, heading 0°)` (first waypoint of the straight path), as
  `tt_capture_run.py` does. Waiting for the user to confirm the placement before driving.
- **Placement failed:** `Rig.place` refused, because the drone was still on the ground (−0.1 m AGL; the simulator start
  had reported −0.12 m AGL, as in the 2026-09-26 sessions).
- Tried (1) the knowledge-base recipe (`docs/knowledge_base/simulator.md`: API control + arm, teleport to altitude,
  hover, move): the drone ended back at the ground; (2) `takeoffAsync` + `moveToZAsync`: the call hung for > 2 min,
  so the script was stopped by its exact PID (2500958); (3) `rae drone up --agl 20`: "could not be got airborne;
  restarting the simulation usually clears it".
- The Husky was not moved by these attempts except by the failed placement's first try (it rests at N −2.68, E 0.87).
- **Decision:** restart the simulator (`rae sim stop`, `rae sim start`), lift the drone first with `rae drone up`,
  then rebuild the track (objects are lost on restart) and place the Husky.
- **Restart** (`experiments/20260930_213342_sim_start/`): READY, drone again at −0.17 m AGL; `rae drone up --agl 20`
  failed again the same way, so it is not left-over state.
- **Diagnosis (step by step):** teleporting the drone 15 m up and reading its height every 0.5 s: it **free-fell** back to the
  ground in ~2 s, and a velocity command afterwards produced no lift (vz 0.00). Motors idle: the flight controller
  accepted commands but produced no thrust. Settings file identical to the 2026-09-26 capture snapshot
  (`experiments/20260926_075818_tth_run01_capture/airsim_settings.json`).
- **Cause found in the code, not in the knowledge base:** `scripts/tt_probe.py` `lift()` (2026-09-26) documents exactly
  this: teleporting a LANDED drone and then hovering lets it free-fall; the fix is to **command the climb first**
  (`moveToZAsync`, not waited on), **then teleport, then hover at once**. Also (`claim()`): calling
  `enableApiControl(True)` again on a drone that is already flying resets SimpleFlight and it free-falls.
  `Rig.ensure_airborne` (used by `rae drone up` and `Rig.place`) and the knowledge-base recipe do not use this order.
- **Fix used:** `tt_probe.lift(car, dr, 20)` → "drone now 20.00 m above the Husky (settled)". `Rig.ensure_airborne` not
  changed during the experiment; logged in the knowledge base (`simulator.md`) for a later fix.

### Step 12 — track rebuilt after the restart; Husky placed for drive 1 (straight)
- `build_test_track.py … --out results/20260930_costmap_drive_test/track_rebuild2`: 2112 objects, **identical** to the
  recorded held-out layout. Parked IMU **123.4 updates/s** (earlier builds 46.6 and 61.2): the simulated IMU updates once
  per rendered frame, so the frame rate is higher now. This can change Mz relative to the training labels; each
  drive's update rate will be checked, and straight vs planned are compared within this session.
- `Rig.place` → Husky at **N 11.63, E 9.12, heading −0.1°**, resting; drone 20.1 m above it.
- **Waiting for the user to confirm the placement** before drive 1.
- **User (2026-10-01): "Do whatever you want and test"** — taken as approval to run the drives and placements
  without asking before each one (simulation only).

### Step 13 — drive 1 (straight)
- `tt_capture_run.py --run 1 --waypoints plan_dinov2_s0/drive_plan.json --path-name straight --tag-prefix cm_straight
  --layout-dir results/20260930_costmap_drive_test/track_rebuild2 --no-place` →
  **`experiments/20260930_231102_cm_straight01_capture`**: gates **PASS** (travel 33.18 m, Husky in 30/30 frames, drone tilt
  p95 5.75°, ground/reported speed 0.917/0.89 m/s, **IMU 91.0 genuine updates/s**). Path reached 33.0 of 33.5 m.
  Strip Mz (rae check segments): rock 1.788, gravel 0.966, smooth 0.0034 (earlier held-out runs: rock 1.14–2.22,
  gravel 0.39–1.04, smooth 0.003–0.008).

### Step 14 — drives 2–6 (planned, straight, planned, straight, planned), each placed by tt_capture_run
- Script: `results/20260930_costmap_drive_test/drives.sh` (log `drives.log`).
- **Results (`drives.log`):** straight drives 3 and 5 **PASS** (`experiments/20260930_231328_cm_straight03_capture`,
  `experiments/20260930_231540_cm_straight05_capture`), path end reached (33.0/33.5 m). Planned drives 2, 4 and 6 **did not
  run**: `Rig.place` → "no stable ground under the drone at the destination". Nothing was driven or recorded for them.
- **Diagnosis:** repeating the placement's drone move for the planned start (station 4 m east of the start, yaw 90°)
  and printing every second: the drone passes near the target, then **settles 2.71 m short** of it and stays there.
  `Rig.place` needs it within 1.5 m before reading the ground, so it waits 60 s and gives up. With the straight path's
  station (4 m north, yaw 0°) it arrives (3/3). Why the drone stalls is not known (move controller with a 90° yaw).
- **Workaround (no shared code changed):** place the Husky at the start with heading 0° (works), then turn it in place
  to 90° with `rae husky turn 90` (`husky_turn.py`, re-places it 0.3 m higher at the same position), then
  `tt_capture_run.py --no-place`.
- Workaround worked: placed at heading 0° ("resting"), `rae husky turn 90` → heading 90.0°, resting.
- **Planned drive 2** → `experiments/20260930_231923_cm_planned02_capture`: gates **PASS** (ground/reported speed
  0.901/0.9 m/s — **the path-drive speed-gate fix verified on its first real drive**; IMU 91.8 updates/s; Husky in 40/40
  frames). Path end reached (41.2/41.7 m); strips crossed: S3 (smooth) only.
  **Tracking was looser than modelled:** cross-track up to 1.93 m (offline model 0.28 m) and heading errors up to 57°
  at the bends: the Husky turns more slowly than the unicycle model. The analysis uses the route actually driven.

### Step 15 — planned drives 4 and 6 (same workaround)
- `drives_planned.sh` / `drives_planned.log`:
  - **Drive 4** → `experiments/20260930_232135_cm_planned04_capture`: path end reached, but gates **FAIL** (speed 1.025 vs
    0.895): the Husky wandered: **82.4 m driven** for a 41.7 m path, cross-track up to **18.7 m**, 81 s. **Invalid.**
  - **Drive 6** → `experiments/20260930_232401_cm_planned06_capture`: **STUCK** at N 18.8, E 19.6 after 14.9 m, next to the
    fallen logs that the obstacle map marks at E 18–20 / N 13–22. **Invalid.** The obstacle map was right; the Husky
    left the planned line.
- **Route check against the obstacle map** (closest raw obstacle cell to the driven route): straight drive 1: 3.03 m
  (cross-track max 0.30 m). Planned drives 2/4/6: **0.42–0.45 m**, all at the first bend (N 13.5–16.5, E 17.4–19.7).
  Planned drive 2: cross-track mean 1.32 m, max 2.38 m, but it stayed off rock/gravel and passed the gates: **valid**.
- **Cause:** at 0.9 m/s the Husky turns much more slowly than the offline unicycle model (heading errors up to 57°), so it
  swings wide at bends and oscillates; with only 1.55 m between the planned line and the logs, a wide swing reaches them.
- **Fixes (tuning, kept separate from results):** (1) replan with a 2.5 m safety margin (the straight path is the same
  line, so the straight drives stay comparable); (2) short tuning drives for a stronger steering gain and a longer
  look-ahead; speed stays 0.9 m/s because speed changes vibration. `tt_capture_run.py` gets `--steer-kp`/`--lookahead`
  pass-through for this.

### Step 16 — replanned with a 2.5 m margin; steering tuned (tuning drives, not results)
- `plan_drive_paths.py … --inflate 2.5 --out results/20260930_costmap_drive_test/plan_dinov2_s0_inflate2p5`: planned path
  41.6 m, 0 m rock/gravel, closest raw obstacle **2.65 m** from the line (old plan 1.57 m). Straight path **identical**.
- `tt_capture_run.py`: new `--steer-kp` and `--lookahead` pass-through. Tuning script `tune.sh`, log `tune.log`.

  | Tuning drive | steer kp | look-ahead | cross-track mean / max | closest obstacle | result |
  |---|---|---|---|---|---|
  | (planned drive 2, old plan) | 0.9 | 2 m | 1.32 / 2.38 m | 0.45 m | PASS |
  | `20260930_232633_cm_tune01` | 2.0 | 3 m | 0.56 / 1.36 m | 1.29 m | PASS, 41.1 m driven |
  | `20260930_232833_cm_tune02` | 3.0 | 3 m | **0.32 / 0.98 m** | **1.67 m** | PASS, 40.6 m driven |

- **Chosen:** kp 3.0, look-ahead 3 m, for **both** paths, so the controller is identical. Final set: 3 straight + 3 planned
  (2.5 m plan), alternating (`final.sh`, `final.log`). Earlier drives (straight 1/3/5 at kp 0.9; planned 2 valid,
  4 and 6 invalid) are kept as a preliminary set.

### Step 17 — final drive set (2026-10-01 03:30–03:40 UTC session clock; `final.sh`, `final.log`)
- Straight 1, 5, 7 and planned 2, 4, 6: all **PASS**, every path end reached. **Straight 3 stuck in the rock strip** after
  15 s (8.5 m; `experiments/20260930_233336_cmf_straight03_capture`), so straight 7 was added (`RUNS="drive 7 straight"`).
- Path error: straight max 0.23–0.35 m; planned max 0.84–0.90 m, mean 0.30 m. Closest raw obstacle: straight 2.99 m,
  planned 1.75–1.81 m. IMU 87–92 genuine updates/s (training runs ~60).

### Step 18 — analysis (`scripts/analyze_drive_test.py` → `analysis_final/`, `analysis_preliminary/`)
- Measured Mz × m: straight 24.55 / 24.16 / 23.51 (mean 24.07); planned 1.33 / 1.13 / 1.22 (mean 1.22): **95 % less**.
  Driven length 33.4 vs 40.5 m (+21 %). Predicted along the driven routes: 19.07 vs 10.32 (46 % less).
- Detour dirt ("outside"): measured Mz 0.037–0.044, predicted 0.32–0.34. Smooth strip 0.002–0.006 measured.
- Preliminary set (kp 0.9): straight 20.4 / 23.4 / 20.9, planned drive 2: 3.49 Mz × m. Same direction.
- Numbers re-checked from `drive_test_summary.json` before writing RESULTS.md (first draft said 22 %, ±5 %, 50 %;
  corrected to 21 %, ±2 % / ±9 %, 46 %).
- Figure `drive_test.png` (`make_figures.py`, .venv-terrain). Simulator stopped (`rae sim stop`) after the drives.
- Write-up: `RESULTS.md`.

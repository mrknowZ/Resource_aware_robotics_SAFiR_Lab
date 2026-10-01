# Data pipeline (import, labels, patches)

### The Husky IMU is really ~40–55 Hz, not 333 Hz
- **Cause:** kinematics update once per rendered frame; 85–90% of 333 Hz samples repeat.
- **Fix:** rebuild the IMU from genuine (changed) samples on a uniform 100 Hz grid, never bridging gaps > 50 ms — `--imu-updates-resample-hz 100` in `scripts/import_scripted_capture.py`. Label band **1–15 Hz** (paper: 1–30 Hz, not representable here). Gate: ≥ 33 genuine updates/s.
- **Note:** update rate depends on location (R12 road: ~32/s three times).

### Drone poses sit 0.6–1.25 s apart
- **Cause:** logged once per image.
- **Fix:** drone-only bracket limit 1.3 s (`--drone-max-pose-gap-s`); held-out interpolation error at 1.26 s: median 3.2 cm, p95 14.6 cm. Unbracketed frames are skipped and listed in `images_skipped.json`.

### Robot inside 5 m patches
- **Cause:** clearance 3.5 m was measured for 2 m patches.
- **Fix:** clearance = patch/2 + 2.5 m → 5.0 m for 5 m patches. Always check with the dark-blob scan + contact sheet.

### Dataset building
- `scripts/build_route_dataset.py OUT --settings SNAPSHOT --capture DIR:RUN:TERRAIN[:SETTINGS]` — per-capture settings snapshot, clock reference, acceptance checks written to `acceptance.json`. Outputs go to `datasets/`.
- Samples are lost mainly to speed variation > ±20% in the 2.8 s window and to run ends; longer routes (≥ 30 m) roughly double yield.
- A single ~22–27 s capture (e.g. one RA01 test-track pilot run) can pass `at_least_10_per_run` and `label_variance_nonzero` yet still fail `mz_not_speed_driven` on marginal grounds (seen: Spearman(Mz, speed) = +0.335 on 13 samples, just over the 0.30 gate) — with so few samples the estimate is noisy; report `accepted: false` as found, do not treat it as proof of a real speed confound without more runs.

### Dataset sample position: which field, which frame (2026-09-26)
- A `dataset.json` sample's `xy_yaw` is `(x_east, y_north, yaw_enu_rad)` metres — `ml/aerial_features/hercules_import.ned_pose_row_to_enu`: `x_enu(east) = y_ned`, `y_enu(north) = x_ned`. It is the robot's position (patch centre), not the drone's.
- Anything given in AirSim world-NED `(north, east)` metres (e.g. a track `layout.json`'s `polygon_ne_m`, or `pose_world_frame.txt`'s `px, py` columns) lines up with a sample via `(n, e) = (xy_yaw[1], xy_yaw[0])` — i.e. swap the pair back. Verified two ways in `scripts/positive_control_pipeline.py` / `scripts/tests/test_positive_control_pipeline.py`: a unit test round-trips `ned_pose_row_to_enu` through the inverse, and on real data (`experiments/20260924_173730_ra01_test03_asphalt_to_gravel_capture`) geometric labels built this way land on the same asphalt/gravel transition as that capture's independently-computed `check.json` segments (`asphalt_1_7m`, `gravel_9_21m`).
- Where: `scripts/positive_control_pipeline.py` (`enu_xy_to_ne`, `classify_point`, `compute_labels`), workstream P of `docs/plans/POSITIVE_CONTROL_PROGRAM_2026-09-26.md`; dry run in `results/20260926_pipeline_dryrun/RESULTS.md`.

### Labelling problems found by the 2026-09-25 documentation pass (recorded, files not changed)
- `results/20260920_wp5_three_way_comparison/dataset/dataset.json` marks its 125 samples `domain: "real"` and its title says "real HERCULES data" — they are **simulator** captures. Its README now says so. Treat that comparison as simulation-only.
- `experiments/20260922_155703_validation_capture` and `experiments/20260924_001015_…_cesium10_01_R01_a2_capture` have `imu_rows = 0` but are not marked INVALID — never use them.
- `results/20260924_cesium10_dataset_attempt1_dronegap0.8` used the same 3.5 m robot clearance as the INVALID attempt 2 but is not marked INVALID; whether its 5 m patches contain the robot was never checked — do not use it.
- 15 legacy captures (2026-09-19/20) moved < 0.5 m and `20260917_185425_hercules_real_capture` has Husky x ≈ −3.4e26 (physics blow-up); `experiments/INDEX.md` flags them.
- Recorders write the map name as a fixed string (e.g. `/Game/CityMap`), so a capture's recorded map is unverified unless the log shows it.

### Motion gates discard rough-terrain windows (2026-09-26, workstream E)
- **Symptom:** the seed-0 test-track dataset (`datasets/20260926_positive_control/`, template gates) kept only 6 of ~78 coarse-rock candidate windows; northbound runs had 2–7 samples, so `at_least_10_per_run` failed.
- **Cause:** `ml/aerial_features/pipeline.py` gates every 5 Hz pose step inside the ±2.8 s label window (`max_yaw_rate_rad_s` 0.2, `max_speed_variation_fraction` 0.2). On rocks the Husky wobbles: per-step |yaw rate| > 0.2 rad/s on 3–16 % of steps while the mean yaw rate is ~0 (no turning), and per-step speed jitters > 20 %. With ~14 steps per window almost every rough window fails. Northbound runs also overshoot speed on the smooth strip (1.0–1.13 m/s vs 0.9 target).
- **How found:** rejection reasons mapped to strips (`dataset.json` `rejected` + `imports/<run>/poses.csv` + `layout.json`).
- **Fix (variant, not a default change):** `scripts/build_route_dataset.py --gate-override KEY=VALUE` (also forwarded by `scripts/positive_control_pipeline.py`). Chosen label-blind: relax only as far as every accepted window still travels 5 m ± 20 % with < 10° net heading change → yaw 1.0 rad/s, speed variation 0.35 (every accepted window travelled 0.86–1.16 × 5 m, heading change ≤ 8.6°; speed variation 0.5 would allow 1.26× and 14°). Result: 249 samples, 32 coarse (`datasets/20260926_positive_control_wingates/`).
- **Lesson:** a gate meant to reject turning/stopping also rejects roughness itself — it would do the same on real rough ground. Always tabulate rejections by surface before modelling.

### Route start too close to the first strip (2026-09-26)
- **Symptom:** northbound runs lose the first half of the fine-gravel strip (19 "image association" rejections); southbound runs lose coarse rock the same way.
- **Cause:** a patch needs an earlier frame in which the robot is ≥ 5 m (clearance) from the patch centre; routes start 1.5 m before the first strip, so the first ~5 m of travel has no usable frame.
- **Fix (for future captures):** start routes ≥ 7 m before the first strip.

### Drone tilt misregisters patches by up to ~3 m at 20 m AGL; the Husky enters patches (2026-09-26)
- **Symptom:** a dark blob at the trailing edge of several patches; in the source frame the Husky sits at the patch edge although its pose is ≥ 5.04 m from the patch centre.
- **Cause:** the nadir homography (`ml/aerial_features/hercules_import.py`, assumption 3) assumes level flight. The glide-controlled drone pitches up to ~7° when it accelerates (mainly the second frame of each run); at 20 m AGL that moves the view ~2–3 m along-track.
- **How found:** Husky yellow bumper used as an offline fiducial on every stored frame (`scripts/pc_registration_check.py`): frame error median 0.37 m, p90 1.81 m, p95 2.42 m, max 2.80 m for patch-source frames; Spearman(error, drone tilt) = 0.57. Not a return of the 2026-09-21 spawn-offset bug: the direction-independent component is ~0.04 m.
- **Impact:** 12 of 249 samples (7 of 155 with template gates) show the Husky inside the patch — **all on rough strips** (the first strip of each run), i.e. a shortcut feature for high Mz.
- **Fix:** remove the flagged samples label-blind (`scripts/pc_exclude_samples.py` → `datasets/*_clean`); report a subset restricted to source frames with error ≤ 1 m. Proper fix (not done): use the full drone attitude in the homography, or reject frames with tilt > ~2°.

### Other test-track observations (2026-09-26)
- Genuine IMU update rate differs by driving direction: northbound ~65–66 /s, southbound ~60 /s (`imu_derivation.updates_per_s`) — a direction-linked difference in the label pipeline.
- Spinifex bushes on the smooth strip have no collision: the Husky drives through them (and is hidden under one in `tt_run13` t = 28.84 s). Bushes are visual texture, not roughness.

### One 56 ms IMU gap blocks a whole run at preflight (2026-09-26, workstream E)
- **Symptom:** held-out capture `experiments/20260926_075818_tth_run01_capture` (gates PASS in `check.json`) produced no samples: `tth_run01: PREFLIGHT BLOCKED` in `datasets/20260926_positive_control_heldout_wingates/logs/`.
- **Cause:** `derive_imu_from_updates` (`scripts/import_scripted_capture.py`) never interpolates across a gap in genuine IMU updates > 50 ms; this run has exactly one such gap (56 ms at t ≈ 16.9 s, a simulator frame hitch). The preflight then measures jitter over the WHOLE resampled series (max |dt/median − 1| = 4.87) and blocks the whole run, although only windows spanning the gap are affected. No seed-0 run had a gap > 38 ms.
- **How found:** preflight log → recomputed genuine-update intervals from the raw `Husky1/imu.txt`.
- **Fix:** none applied (the rule is the same for every run; the run is excluded and reported). If more runs are lost this way, make the preflight per-segment (reject only windows that span a gap) rather than raising the 50 ms limit.

### The held-out track's `_E11` survey frames are duplicates of the `_E8` frames (2026-09-30)
- **What happened:** building the first cost map, the 9 held-out frames `heldout_N{19,29,39}_E{5,8,11}_20m` looked like a
  3 × 3 grid, but the `_E11` frames' drone position (`drone_husky_frame_ned`, E ≈ 8.35) equals the `_E8` frames'. There
  are only 6 distinct views; the train track has the same problem (`frames/_excluded_drone_did_not_move/`).
- **Why:** the drone did not move east for the E11 shots (same cause as on the train track); the file name records the
  requested position, not the achieved one.
- **How found:** printing every frame's metadata before cutting patches.
- **Fix:** use only `_E5` and `_E8` frames; always place frames by their metadata, never by the file name.
- **Evidence:** `results/20260926_test_track_heldout/frames/*.json`; `results/20260930_costmap_heldout/RESULTS.md`.

### Obstacles from survey depth: a single ground fit and image edges both fake obstacles (2026-10-01)
- **What happened:** the cost map (like the paper's) has no obstacle layer, so a drive plan could cross trees. The first
  obstacle mask from the 20 m survey depth (height above one quadratic ground fit > 0.5 m) blocked plain dirt at the
  planned start.
- **Why:** (1) one smooth surface cannot follow local terrain (0.3–0.7 m of "height" south of the track); (2) after
  adding a local-ground filter (8 m grey-scale opening), a slope within ~4 m of an image edge still leaves up to ~0.5 m,
  because the filter cannot see the lower ground beyond the edge.
- **How found:** printing the height grid around the start and comparing with the photo (plain dirt).
- **Fix:** obstacle = taller than 1 m, or taller than 0.4 m with steep sides (> 45°); all frames that see a cell must
  agree; the already-driven track area is exempt. Obstacles then match the photos (trees, fallen logs, the parked
  Husky). Depth FOV is the AirSim default 90° (verified by overlay; only the Scene image has capture settings).
- **Where:** `ml/costmap/costmap.py` (`depth_heights`, `obstacle_cells`, `combine_frames`, `inflate`),
  `scripts/plan_drive_paths.py`. **Evidence:** `results/20260930_costmap_drive_test/WORKLOG.md` steps 2–5.

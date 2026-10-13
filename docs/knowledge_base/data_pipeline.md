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

### Paper-config 1.5 m patches: the label builder refuses the paper's window (2026-10-02, W2)
- **What happened:** `datasets/20261002_paper_regA_{seed0,heldout}_drone_p15_strict_INVALID_window_too_short` (patch 1.5 m,
  spacing 0.3 m, window = patch/speed as in the paper) kept 9 / 6 samples of ~1200 / ~690 candidates; acceptance failed.
- **Why:** `ml/aerial_features/pipeline.py window_labels` requires 2·α·f_lo ≥ 2 (two cycles of the 1 Hz band edge, a project
  rule, not the paper's). 1.5 m at 0.9 m/s is a 1.67 s window; only windows driven at ≤ 0.75 m/s (the Husky slowing on
  rock) pass — so the few survivors are speed-selected (Spearman Mz–speed −0.32, gate 0.30). Rejections: "window too short
  for two low-band cycles" 1077 / 621.
- **What the window really resolves (IMU resampled to 100 Hz, `welch_psd` nperseg = min(256, n), always ONE Hann segment
  at these lengths):** 1.67 s → Δf 0.60 Hz, first in-band bin 1.20 Hz; 2.00 s → Δf 0.50 Hz, first bin **1.49 Hz** (the
  0.995 Hz bin falls just below 1 Hz); 2.78 s (the 2.5 m study) → 1.17 Hz; the paper's 1 s → 1.98 Hz. So the two-cycle
  gate does not make the 1 Hz edge "meaningful": the effective lower edge is set by the bin grid, and a speed-dependent
  window gives a speed-dependent bin grid.
- **What was built instead (a declared DEVIATION, not a silent change):** `--label-window-min-s 2.0`
  (`scripts/build_route_dataset.py`, `positive_control_pipeline.py`; pipeline key `min_label_window_s`): window =
  max(1.5 m / speed, 2.0 s), band unchanged (1–15 Hz), gate unchanged. In practice almost every window is exactly
  2.00 s (≈ 1.8 m of travel for a 1.5 m patch), so all samples share one bin grid (effective band 1.49–15 Hz).
  Datasets `datasets/20261002_paper_*_p15w2*`. Whether to accept this or relax the two-cycle rule is the user's call.
- **Evidence:** `results/20261002_paper_completion/datasets/README.md`, `stats_regionA.md`.

### Mp_sim: a commanded tractive-energy proxy from the control log (2026-10-02, W2)
- **Definition (plan §3, never called measured Mp):** Mp_sim = ∫ max(throttle, 0)·max(speed, 0) dt over the label window,
  zero-order hold of each control tick, clipped to the window (`ml/terrain_costs/labels.py compute_mp_sim`), Gaussian
  smoothed like Mz/Mω. Units throttle·m. A window the log does not cover, or with a tick gap > 0.5 s, gets no value
  (`Mp_sim_absent` reason), never 0. **First choice 0.25 s was wrong:** the capture loop pauses 0.30–0.34 s at every
  drone image (~every 1.25 s; all 2026-10-02 captures), so every 2 s window had a "gap" and the first Location C build had
  Mp_sim on 0 of 429 samples (kept: `datasets/*locC*_SUPERSEDED_mpsim_gap025`). The simulator keeps applying the last
  command during the pause, so the hold is exact for the throttle; the limit is now 0.5 s (test
  `test_mp_sim_capture_loop_pause_is_held_not_missing`). Fixed before any Mp_sim model was trained. Captures without `Husky1/control.txt` (all captures before 2026-10-01, incl. the
  Region A BEV runs) have no Mp_sim field at all.
- **Clock verified:** control.txt `t` = `getCarState().timestamp − t0_ns`, the pose log's clock. Check
  `scripts/verify_control_clock.py`: the pose log interpolated at each control tick reproduces the tick's logged (n, e) to
  a median 6–9 mm; best lag 7–15 ms (the position is read in a separate RPC just before the state) on 4 captures from
  three sites. Negligible against a 2 s window.
- **Where:** importer writes `control.csv` (t, throttle, speed) + manifest key `control_csv`
  (`scripts/import_scripted_capture.py export_control_log`); pipeline computes per window; `pair_view_datasets.py` carries
  the drone build's value; trainers/CV accept `--metric Mp_sim` and refuse datasets where any sample lacks it.
- **Tests:** `ml/terrain_costs/test_labels.py` (constant throttle·speed → known value, brake → 0, hold clipping, gaps → nan),
  `ml/aerial_features/tests/test_pipeline.py` (known value through the builder; no log → absent; partial log → absent
  outside its span).

### Multi-view samples and camera distance (2026-10-02, W2)
- `--multi-view` (pipeline `multi_view`): every valid candidate frame of a patch is cut and listed in
  `sample['views']` (image, patch_sha256, image_time_mapped, image_lead_s, robot_clearance_m, centre_offset_px,
  camera_distance_m, best). The single-view `image` (best = nearest the image centre) is unchanged and is one of them.
- Front frames carry `camera_center_enu_m`, so each sample/view records `camera_distance_m` (horizontal camera → patch
  centre). Drone frames carry it too: there it is the drone's horizontal offset from the patch, not a range.
- Robot-in-patch removal for multi-view: `pc_registration_check.py --views` checks every view; `pc_exclude_samples.py`
  drops samples whose best view is flagged (old rule) and prunes flagged extra views (Region A: 6 + 4 views).
- `scripts/expand_views.py` makes one row per (patch, frame) (`physical_patch_id` groups them; keep a patch in one fold).

### Front BEV patches beyond ~4 m are misregistered by the flat-ground assumption (2026-10-02, W2)
- **What:** in `datasets/20261002_paper_regA_*_front_dist1to10_byview`, the same physical patch seen from 6–10 m often shows
  a different surface than from 2 m (e.g. a fine-gravel patch looks like smooth red ground from 7 m).
- **Why:** the BEV plane is the ground height under the robot at the frame time; a patch dz higher/lower than that plane,
  seen d metres away from a camera h = 0.78 m up, is drawn ≈ d·dz/h further/closer (12.8·dz at 10 m).
- **How found:** contact strip of one patch across distances; then `results/20261002_paper_completion/datasets/
  bev_height_check.py` with dz estimated from the robot's own z when it later stood on the patch (over-estimates on rock):
  median implied shift 0.09 m (1–2 m bin), 0.55 m (4–5 m), 1.13 m (6–7 m), 2.5 m (9–10 m).
- **Status:** not fixed (the paper's BEV has the same assumption, and part of its Fig. 3 degradation is this). Any Fig. 3
  result must say that at ≥ 5 m the label often belongs to ground ~1 m away. Files `bev_height_check_regA_*.json`.

### `.venv-terrain` pytest needs `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` (2026-10-02)
- `.venv-terrain/bin/python -m pytest` fails at start-up in the anyio plugin (`No module named '_pytest.scope'`); with the
  variable set, all 77 tests of `ml/aerial_features/tests ml/terrain_costs ml/costmap` run.

### Mp_sim follows the speed controller, not the patch (2026-10-02, W2) — a finding, not fixed
- **What:** on the new captures (Locations A, C, D, 0.9 m/s PI controller, no brake) Mp_sim per sample correlates with the
  mean throttle of the 5 s BEFORE its window at Spearman 0.96 (A), 0.72 (C), 0.99 (D); with the window's grade 0.46 / 0.30 /
  0.12; with Mz −0.12 / 0.01 / 0.21. Per-surface means do not follow roughness (A: coarse rock 0.39 < smooth 0.59 < fine
  gravel 0.92).
- **Why:** the PI integrator carries state for > 10 s: after a downhill overspeed (C run 01: ~13 % down over 2 s, speed 1.29 m/s,
  throttle → 0) the throttle stays at 0.06–0.17 for the rest of the run on ground that needed 0.4–0.47 before. The Husky
  model's rpm is pinned near 500 while driving, so the throttle sets torque, and the controller, not the ground under the
  patch, decides how much is commanded.
- **How found:** `results/20261002_paper_completion/datasets/mpsim_profile.py` (per-run sequences, grade from the robot's
  own z, prior throttle from control.txt); `mpsim_profile_loc{A,C,D}.json`.
- **Consequence:** a model that predicts Mp_sim from an image can only learn grade and controller state; a "skill" on
  Mp_sim must be compared with a prior-throttle / position baseline before it is called terrain-energy prediction.
  Proper fix (not done): open-loop constant-throttle drives (measure speed loss) or a controller without integral memory.

### The new Location A/C/D captures have a level front camera (2026-10-02, W2)
- `experiments/20261002_*_pc{A,C,D}_run*_capture/airsim_settings.json`: `Husky1.Cameras.front_center.Pitch = 0.0`;
  measured camera pitch −1.4…−1.8° (vehicle only). The Region A BEV captures of 2026-10-01 were taken at −20° (measured
  −22.5°). The BEV is still registered (each frame's own pose), but the front view at A/C/D is a different camera
  geometry: nearest usable patch centre ~1.6 m (vs 1.26 m), stronger stretching. Do not pool front results across the two
  without saying so. Settings restore: `results/20261001_bev_vs_drone/WORKLOG.md` step 4.

### Isolated IMU gaps: per-window policy (2026-10-02, W2) — the fix planned above, now applied
- 4 of 7 valid Location C captures had 1–3 isolated genuine-update gaps of 52–78 ms (frame hitches at ~57–61 updates/s)
  and were blocked whole at preflight (first build kept: `datasets/*locC*_SUPERSEDED_wholerun_preflight`, 3 runs, 193
  samples). New opt-in `--imu-gaps-per-window` (`import_scripted_capture.py`, `build_route_dataset.py`,
  `positive_control_pipeline.py`): the gap stays unbridged and becomes a preflight warning; `window_labels` still rejects
  every window that spans it ("irregular or gapped IMU sampling", 13 windows at C). Used for all A/C/D builds; Region A
  (2026-10-01 captures) had no such gap, so its builds are unaffected. Test
  `scripts/tests/test_research_integrity.py::test_isolated_imu_gap_blocks_run_unless_per_window_policy`.
- Not a rescue of failed runs: captures that failed the capture gate (e.g. D runs 06–08 at 28 genuine updates/s, which
  have a gap every ~0.5 s) are excluded before the build by their `check.json`.

### The bumper detector can pick another yellow object (2026-10-02, W2)
- At Location D, 4 samples got frame errors of 10.8–14.7 m: the largest "yellow" blob was an object at the image edge,
  while the Husky sat where its pose projects (inspected). The bumper rule could not judge these 4 samples; the dark-blob
  scan of the cleaned set is clean (max 3 % very dark pixels, all inspected tiles are rocks/bushes). 6 A samples had no
  detection at all. Treat `frame_err_m` > 5 m as a detector failure, not a registration error.

### Drone camera is body-fixed: tilt-aware projection halves the registration tail (2026-10-02, W5)
- **What happened:** drone patches were cut with the level-flight nadir homography (`hercules_import.py` assumption 3,
  yaw only). Bumper-fiducial frame error p95 2.2–2.8 m at every site (see "Drone tilt misregisters patches" above),
  and in the paper-completion study the front camera beat the drone and blurring drone patches helped them.
- **Cause:** camera '3' has no `Gimbal` block in any capture's `airsim_settings.json`; it is rigidly fixed to the
  airframe, and the glide-controlled drone tilts up to 6–10° (p90 ~4.8°). At 20 m AGL 1° ≈ 0.35 m.
- **How found / verified:** `scripts/drone_tilt_registration_check.py` recomputes, from logged poses only, the level
  and a tilt-aware homography for every frame and maps the detected bumper with each (bumper never used to build).
  Regressing the level error on the shift the tilt model predicts: slope 0.74–0.98 along-track, 1.10–1.38 lateral,
  r 0.65–0.92 at all 5 sets (a gimbal would give ~0). Tables: `results/20261002_paper_completion/registration/`.
- **Fix (opt-in; default unchanged):** `--drone-projection tilt` (full attitude slerp-interpolated at the image time ∘
  mount Roll/Pitch/Yaw from the settings; `hercules_import.tilted_world_to_pixel`) and `--drone-ground husky_track`
  (per frame, plane at the Husky track height nearest the boresight ground point) in `import_scripted_capture.py`,
  `build_route_dataset.py`, `positive_control_pipeline.py`. With zero roll/pitch it equals the old homography to
  1e-9 (tests `ml/aerial_features/tests/test_tilt_projection.py`). Datasets: `datasets/*_tiltreg*` (Region A built
  2026-10-02: robot-in-patch flags 40 / 24 samples under level → 0 / 0 with tilt; Locations A/C/D_r7 pending, see the
  W5 PAUSED entry in `results/20261002_paper_completion/WORKLOG.md`).
- **Evidence (same frames, level → tilt_track):** p95 2.19–2.60 → 1.13–1.36 m, max 2.7–3.1 → 1.6–2.2 m (except one C
  frame 3.9 m under every projection), median 0.37–0.46 → 0.34–0.39 m; frames tilted > 3°: median 0.95–1.74 → 0.74–0.97 m.
- **Limits:** (1) frames with tilt ≤ 1° get a slightly higher median (≈ +0.03…0.1 m): the cruise pitch (mean −0.2…−0.3°)
  shifts them along-track toward the fiducial's own offset (−0.1…−0.2 m mean along error under every projection:
  height parallax of the yellow body + centroid vs pose origin), while their lateral scatter halves; (2) a residual
  ~0.8 m median remains on strongly tilted frames — candidate: the attitude is logged only once per image, ~0.24 s
  AFTER it (getMultirotorState is called after simGetImages returns) and ~1 s after the previous row, so the
  interpolated attitude is uncertain while the drone pitches; a time-offset scan has its minimum near +0.2 s, not used
  (choosing it with the fiducial would fit the test). Proper fix for future captures: log the drone state
  immediately BEFORE and AFTER each `simGetImages`, or read `ImageResponse.camera_orientation`/`camera_position`.

### Gimballed drone camera (E5): level projection now registers; a constant ~0.3 m along-track fiducial offset remains (2026-10-04)
- **What happened:** the E5 captures (`experiments/20261003_*_pg{A,C,D}_run*`, software gimbal, `scripts/gimbal.py`) were
  built with the unchanged W2 recipe and the level projection.
- **Result:** render-time camera tilt from nadir is median 0.008°, p95 0.17°, max 0.71° over 669 images, while the
  drone body reaches 9.5°. Bumper error with the level projection: p95 0.41 / 0.55 / 0.47 m (D / C / A), down from
  2.2–2.6 m without the gimbal. The error no longer tracks drone tilt: slope 0.05–0.06 along-track and −0.01…−0.22
  lateral, against 0.78–1.38 before. Robot-in-patch flags: 0 (2026-10-02 level sets: A 21, C 24, D 9 samples).
- **Do not use `drone_tilt_registration_check.py`'s `tilt_*` columns on gimballed captures.** They apply the drone
  body attitude to a camera that is already nadir (double correction, p95 1.2–1.8 m). Use the `level_*` numbers.
- **Open (cause not found):** the level error has a near-constant along-track mean of −0.29…−0.33 m (SD ≤ 0.13 m).
  Tilt-corrected 2026-10-02 frames gave −0.12…−0.23 m.
  - Excluded: the drone position. The render-time `ImageResponse.camera_position` equals the importer's interpolated
    drone pose to 3–4 cm along-track.
  - Excluded: the camera mount offset, which is (0, 0, 0.1) in both the settings and the gimbal call.
  - About 0.1–0.2 m on a 1.5 m patch. It is constant, so it is not tilt-driven.
- **Also seen:** Location C had 20 isolated 51–84 ms genuine-IMU gaps over 8 runs (D 1, A 1). The per-window policy
  rejected 71 windows, mostly on fine gravel, so C yields fewer fine-gravel samples. Labels are unaffected.
- **Evidence:** `results/20261003_gimbal_experiment/registration/g1_camera_tilt.json`, `g2_registration.md`,
  `datasets/README.md`, WORKLOG section "E5-builder".

### Real DJI Mini 5 Pro video: per-frame telemetry, wrong file clock, oblique gimbal (2026-10-08, session 3)
- **What happened:** the session-3 drone video (`experiments/20261007_jackal_outdoor_s3/drone/DJI_20261007172955_0016_D.MP4`)
  has no SRT file and no logged altitude, gimbal angle or sync shot.
- **Found:** MP4 track 2 (`djmd`, `dvtm_Mini5Pro.proto`) carries one protobuf record per frame: drone clock µs (3.1.2),
  GPS lat/lon (3.3.4.1.2/3, doubles), altitude mm (3.3.4.2), aircraft attitude 0.1° (3.3.3.x, inferred), gimbal
  quaternion w,x,y,z (3.4.4.1–4). Gimbal is −70° (oblique) most of the flight, −90° only for frames ≈ 36 000–43 200.
- **Pitfall:** the file's creation time (21:29:55 UTC) is not the robot's time: drone-vs-robot GPS tracks fit best at
  ≈ −400 s (median 11 m). Do not cut patches from the file time; align with the robot detected in the video
  (plan `docs/plans/S3_DRONE_PATCH_DATASET_PLAN_2026-10-08.md` §4). Altitude-derived height (≈ 10–15 m) and the robot's
  pixel size (≈ 7 m at 74° HFOV) disagree by ≈ 2× — calibrate scale from the robot, unresolved.
- **Evidence:** `experiments/20261007_jackal_outdoor_s3/drone/WORKLOG.md` Steps 2–5.
### Session-1 D435 MP4: random seeking fails past ~36 k frames (2026-10-05)

- **What happened:** reading `datasets/field/20260926_jackal_outdoor_s1/clean_v1/media/d435_color.mp4` with OpenCV
  `cap.set(CAP_PROP_POS_FRAMES, f)` returned no image for `f` ≥ ~50 000 (frame 35 641 worked; 50 000, 60 000, 69 127
  failed).
- **Why:** the file is complete (sequential `grab()` reaches all 82 036 frames, the same count as
  `d435_color_frames.csv.gz`). Only the seek fails, most likely from sparse keyframes or the container index. Not
  investigated further.
- **Fix:** read frames in increasing order with `grab()` up to the wanted index, then `read()`. See `s1_frame()` in
  `results/20261005_week08_presentation/make_ugv_samples.py`. ffmpeg is not installed on the desktop.
- **Evidence:** the probe in the 2026-10-05 session; `real/real_ugv_ground_patches.png` shows frames 35 k–69 k.

### Real drone patches: oblique frames misplace patches by 0.5–0.9 m without rectification (2026-10-08)
- **What happened:** first full cut of session-3 drone patches: 2693 of 4320 checked views failed the independent check
  (robot detected in the view frame, mapped back to odometry metres, vs odometry; gate 0.4 m).
- **Cause:** the anchor frame's ground mapping was a flat similarity. The DJI gimbal is −70° (oblique) most of the flight,
  so scale varies across the image; extrapolating 3–7 m from a fit over ±1.6 m drifts. Nadir views were fine.
- **Found by:** splitting check errors by gimbal pitch — nadir median 0.147 m (90 % ≤ 0.4 m), oblique 0.642 m (19 %),
  growing with distance (3–4 m: 0.33, 5–7 m: 0.85).
- **Fix:** rectify the anchor frame to a virtual nadir view, K·Rx(δ)·K⁻¹ with δ = −(−90° − pitch) (sign −1), focal 2590 px
  at 3840 (Mini 5 Pro spec) before the fit (`scripts/field/cut_drone_patches.py`).
- **Evidence (oblique test 21:25:30–21:27:30, 2663 views):** sign −1: median 0.107 m, 97 % ≤ 0.4 m; sign +1: 1.380 m.
  Focal 2200 / 2590 / 3000 px (sign −1): median 0.165 / 0.107 / 0.118 m — the spec value is best, not fine-tuned.

### Real drone video: false robot detections when the camera is level; patch cache evicted needed frames (2026-10-08)
- **False detections:** with the gimbal level (take-off/landing) the yellow-bar detector fired on other objects (the
  remote controller at 21:40:20). Fix: a detection counts only with gimbal pitch ≤ −60° (cutter and dataset builder).
  Detector precision on downward frames: 40/40 on a random contact sheet; recall 0.89.
- **Cache bug:** 202 patches were `frames_missing`: frames were evicted below the NEXT patch's earliest frame, but
  later patches (sorted by their last frame) can need earlier ones. Fix: evict below the suffix minimum.

### Real drone video 0022: robot missed at 960 px; people not caught by one detector alone (2026-10-09)
- **Robot recall 0.17:** the drone flew higher over yellow-green grass. At 960 px the bumper bars were about 20 px and
  fragmented, and their bright parts (V ≈ 254) fell below saturation 110. Fix: `track_robot_in_drone_video.py --width
  1920 --yellow-lo 12 70 120` gives recall 0.85, precision 40/40. Video 0016 keeps the defaults.
- **People:** a COCO person detector on a 1.5 m patch scored partial people 0.12–0.23 and missed one full person. In the
  full frame it scored a white-shirted operator seen from above at only 0.13. A white-pixel rule missed legs.
  - Fix: `scripts/field/screen_people_in_views.py`. A view is excluded if a full-frame person box (≥ 0.05) overlaps the
    patch footprint (`corners_px` from the cutter) OR the patch-level score is ≥ 0.10 (R2) / 0.25 (R1).
  - Evidence: contact sheets of the riskiest kept views (by white/dark fraction) are clean.
- **Pitfall:** do not match patch scores between two cuts by file name. That gave a false "missed person" alarm.
  HEVC seeking with OpenCV was tested exact (seek vs sequential difference 0.00).
- **Pitfall:** rebuilding a dataset in place overwrites the `dataset.json` that finished results reference by
  SHA-256. Build new combinations in a new folder. v1 was regenerated byte-identical with the bb9751b builder.

### Session-3 full verification (2026-10-09/10): what was checked and what was found
- **Every frame:** `scripts/field/verify_robot_track.py` checks the robot detected in every downward frame against
  odometry, using a leave-one-out local fit. 50 877 frames: median 1.7–2.1 cm and 1.6–2.0°. Flags come in 2–5 s
  clusters (bad frame-to-frame homographies propagate through the ±2 s chain), not as scattered jitter.
- **Every reading:** `scripts/field/verify_label_windows.py`. No IMU/odometry gaps and no missing power. About 8 % of
  windows contain a stop, a sharp acceleration or a joystick release; such readings reflect the driving, not the
  ground. Spikes are real events (curb ramp, bumps) or driving artefacts.
- **Every patch, by eye** (13 contact sheets): no robot, no person, no wrong place. Time-window surface labels are wrong
  at boundaries (±5 s), so 23 patches go to `transition`. Motion-blurred patches exist; sharpness depends on the
  surface (concrete is smooth), so the blur rule is relative (< 0.4 × surface median).
- **Insight:** within asphalt, Mz ranges 0.16–0.61 on patches that look identical and cracks do not read higher. The
  variation within a surface is mostly not visible from above, which explains why models only match surface type.
- **Pitfall:** a step-1 (every-frame) track makes the patch cutter WORSE (R2 327 vs 359 patches) because more chained
  homographies accumulate error. Cut with step 4 and verify with step 1.
- **Pitfall (mosaic):** each frame is aligned from a few metres of robot track, so cells far from the robot drift by
  metres (a boardwalk appeared twice, 11 m apart). `build_odom_mosaic.py --max-dist 4` limits painting to 4 m.

### Session 3: odometry, robot GNSS and drone GNSS disagree by metres; no global waypoints (2026-10-10)
- **What happened:** to export routes in WGS84, an odometry → ENU similarity was fitted on the robot's own GNSS track.
  The residual was 11.6 m on R2 and 26 m on R1, and the R2 fit preferred a reflection.
- **Checks:**
  - lag ±5 s does not help;
  - `odom/filtered` is identical to the wheel odometry (no IMU heading fusion);
  - with the drone's GNSS as referee (nadir frames, drone above the robot), odometry vs drone GNSS still gives 5.7 m
    (R2) and 22 m (R1);
  - robot GNSS vs drone GNSS: median 5.6 m (R2) and 13 m (R1).
- **Cause (best reading):** both GNSS receivers are standalone (no RTK), and wheel odometry heading drifts over long
  skid-steer drives. Locally (a few metres) odometry is accurate: per-frame checks are within 2 cm, which is what the
  patch work needs. Globally it is not. The reflection is unexplained; treat it as an open question, not a fact.
- **Consequence:** deployment routes cannot be followed by GNSS in an 8 m corridor. Use a known start point identified
  on the drone map, then odometry over short routes or landmark guidance, or add RTK.

### Real D435 front camera: mount pose not recorded; estimated from ground motion (2026-10-10)
- **What happened:** the paper's BEV projection needs the camera's height and tilt on the robot. The robot's TF tree
  has no camera_0_link → robot transform, and nobody measured it.
- **Tried:**
  - (1) Matching gradients against the drone mosaic: NCC ≈ 0.07–0.09, not identifiable, because the D435 view of
    asphalt or grass has too little texture at 640×480.
  - (2) Odometry-scaled plane-homography search: shallow minimum; 0.69 m sits at the edge of the IQR.
  - (3) **Used:** decomposing the RANSAC ground homography between frames 0.4 s apart on straight drives
    (`cv2.decomposeHomographyMat`, normal closest to "up", height = odometry distance / |t|). 62 pairs: height
    median 0.504 m (IQR 0.45–0.70), tilt 3.9° UP (IQR 2.7–4.6), roll −1.5°. This agrees with (1) (0.47 m, 2° up) and
    with the horizon at about 3° above the image centre.
- **Consequences:**
  - The camera cannot see ground closer than about 1.9 m.
  - A 1.5 m patch is 88 px tall at 2 m but 27 px at 5 m and 11 px at 8 m.
  - Mount error mainly scales and shifts the far patches.
- **Fix for the future:** measure the camera height and tilt on the robot (tape and level), or add the camera link to
  the robot URDF.

### Front-camera BEV: lateral offset and mount yaw were hard-coded to 0 (2026-10-11)
- **What happened:** in a readiness audit for the measured-calibration rerun, `cut_front_camera_patches.py` turned out
  to use only height, pitch and roll, plus a forward offset (default 0.20 m). It hard-coded lateral offset = 0 and
  mount yaw = 0, so a physical measurement of those two could not have been applied.
- **Fix:** shared model `scripts/field/front_camera_model.py` with all six mount values. Calibration format
  `jackal_d435_mount/v1` (`config/field/camera/`); legacy flat files are still accepted.
  - Regression: a recut with the estimated calibration reproduces all 9 176 front patches byte-identically.
- **Validation tool:** `scripts/field/check_front_camera_calibration.py` (grid overlay, BEV vs drone, ground-motion
  reprojection).
  - The ground-motion score separates the estimate from a deliberately wrong level 0.30 m mount only weakly:
    median 9.1 px against 11.8 px (94 pairs).
  - Use it as supporting evidence next to the overlays, not as proof of a calibration.
- **Measurement protocol:** `docs/field/D435_MOUNT_MEASUREMENT_PROTOCOL.md`; template
  `config/field/camera/j100_0751_d435_mount_MEASURED_TEMPLATE.json` (the loader refuses missing values).

### Pre-traversal Jackal LiDAR geometry: nominal transform exists; feature coverage is not a prediction (2026-10-10 EDT)
- **What happened:** the real LiDAR→Mz workstream had saved VLP-16 clouds but no patch-aligned geometry feature table. A nominal LiDAR extrinsic seemed unknown during initial inventory.
- **Why / cause:** the old `build_trajectory_labels.py` uses scans for closest-obstacle and observed-area outcomes, not a future-ground patch input. The nominal transform was simply not checked in the saved static TF and URDF.
- **How found:** session-2 `tables/tf.csv.gz` and `robot_description.txt` give `base_link → lidar3d_0_link` identity and `lidar3d_0_link → lidar3d_0_laser` z=0.0377 m; S1/S2 NPZs identify `lidar3d_0_laser`. The odometry table provides planar x/y/yaw.
- **Fix / current implementation:** `scripts/field/build_lidar_patch_features.py` selects a scan about 3 s before each 1.5 m traversal and maps the future patch footprint into that sensor frame. It extracts fixed interpretable geometry features and flags missing or sparse patches. It does not tune to Mz. The synthetic geometry fixture passes; system Python plotting failed because its matplotlib binary targets NumPy 1 while NumPy 2 is installed, so the existing `.venv-terrain/bin/python` was used for the alignment figure. No package was installed or changed.
- **Evidence and limit:** `results/20261010_lidar_mz_readiness/README.md`, `s1_features_EXPLORATORY.csv`, `s2_features_EXPLORATORY.csv`, `alignment_examples.png`: 1,423/1,427 S1 and 1,241/1,241 S2 patches have enough points. Four plotted footprints visually fall ahead of the robot. This does **not** physically validate LiDAR mounting/tilt or prove LiDAR predicts Mz; S1/S2 surface and site are confounded. The M3 model gate remains NOT TESTED.

### Direct VLP-16 packet decoder replaces the ROS transform-node replay (2026-10-11)
- **Problem:** `convert_velodyne_packets.sh` replays the whole bag in real time and records a full-size points bag
  (about 13 GB for s3 R1), which the disk could not hold.
- **Fix:** `scripts/field/decode_velodyne_scans.py` decodes `velodyne_packets` straight from the MCAP with numpy,
  following `rawdata.cc` `unpack_vlp16` and `VLP16db.yaml`.
- **Validated** against the official node on 25 s of s3 R2: identical scan stamps, median nearest-point distance
  0.09 mm, 98.8 % within 5 mm. `--min-range 0.9` matches the node's default.
- **Pitfall:** the session-3 bag tars extract to `bags/` with the same `metadata.yaml` name. Extract each bag into
  its own folder.

### `--all-motion` labels count every named pass twice (2026-10-11)
- `build_trajectory_labels.py --all-motion` emits patches for the passes AND for the motion stretches that contain
  them (s1 515/515, s2 552/552 duplicated).
- Use `kind == 'motion'` only (as in session 3). Duplicates would inflate test n and correlations.

### Camera mount per session from homography decomposition (2026-10-11)
- `scripts/field/estimate_camera_mount.py`:
  - s3 0.51 m / 4.2° up (reproduces 0.50 / 3.5–3.9);
  - s1 0.54 m / 2.5° up;
  - s2 0.80 m with IQR 0.42–1.57 m. That is unreliable on grass (blades break the planar assumption). Rule: if the
    IQR exceeds the median, use another session's mount.

### Jackal timing: odometry velocity lags its pose by 100 ms; D435 stamps 34–45 ms early vs IMU (2026-10-11)
- **What happened:** a timing audit of all four recordings (s1, s2, s3 R1, s3 R2), to check time sync between the
  front camera, the drone and the robot.
- **How found:**
  - The image yaw rate (GPU phase correlation of consecutive D435 frames) was cross-correlated with the IMU gyro z:
    r 0.92–0.98, and the fitted scale matches camera_info fx to within 1–7 %.
  - Odometry pose-derived rates were cross-correlated with the reported `vx` / `wz`.
- **Result:**
  - Camera stamps are early by 34–45 ms relative to the IMU.
  - The odometry pose is late by 14–45 ms relative to the IMU.
  - Odometry `vx` / `wz` are exactly 100 ms behind the pose: the controller reports a rolling average.
  - At 0.54 m/s this totals ≤ 5 cm, small for 1.5 m patches.
- **Pitfall:** do not time-align with odometry `wz` / `vx` (100 ms late); use the pose or the IMU. Earlier clock
  alignments fitted against the pose are unaffected.
- **Also found:**
  - s1 LiDAR exists only from minute 19 (with a 13 min hole).
  - The LiDAR is level (plane slope ≤ 0.45°) at 0.29–0.30 m above hard ground, but only 0.21 m above grass: it sees
    the canopy.
  - 71/952 drone patches use an image taken after the robot passed.
- **Evidence:** `results/20261011_data_audit/` (`AUDIT.md`, `camera_imu_lag.md`, `stream_timing.md`,
  `lidar_mount_check.json`); scripts `scripts/field/audit_*.py`.

### D435 mount from its own depth stream: 0.452 m, 3.7° up — not 1 m (2026-10-11)
- **What happened:** the front-camera mount was never measured; the user's guess was about 1 m and tilted down.
- **How found:** ground-plane fit in the D435 depth frames.
  - Extraction: `scripts/field/extract_depth_frames.py` (compressedDepth = 12-byte header + PNG).
  - Fit: `scripts/field/camera_mount_from_depth.py`, RANSAC + SVD on hard ground, 4 684 frames.
- **Result:**
  - height 0.452 m ± 0.006, pitch 3.7° UP, roll 0.9°; the same in s1 (0.453) and s3 (0.449), so the mount did not
    change between sessions;
  - on grass the plane is at 0.38–0.40 m (canopy, matching the LiDAR's 8 cm);
  - the homography estimate (0.50 m, 3.5° up) was close.
- **Use:** `config/field/camera/j100_0751_d435_mount_DEPTH_20261011.json` (status `derived_from_depth`, not measured).

### Session registration with the LiDAR: works to about ±1 m; pitfalls (2026-10-11)
- `scripts/field/register_sessions_lidar.py` registers s1/s2 drives into the s3 odometry frames:
  - structure points above the local ground;
  - 40 s windows;
  - GPU FFT search over yaw and shift, then ICP;
  - accept on match share, RMS and a margin over the next-best solution;
  - propagation from neighbouring windows.
- **Result:** s1 902/912, s2 689/689 patches.
- **Pitfalls found:**
  1. A level-based height cut (0.4 m above the robot) turns sloped ground into "structure" (s2 slope). Use the local
     ground.
  2. The s3 target must be a short visit (≤ 80 s): odometry heading drift gave 19.8 m GNSS misfit over 162 m.
  3. Straight roads with regular lamp posts give false matches about 9 m along the road. A yaw-uniqueness test does
     not catch this; a margin between ICP solutions from distinct peaks does.
  4. 150 s windows are worse than 40 s (odometry bends).
- **Accuracy:**
  - neighbouring windows agree to 0.4–2.4 m;
  - road paint vs the s3 drone mosaic shows sideways errors of 0.1–1.2 m;
  - paint-based refinement failed: no along-track uniqueness, and the mosaic drifts away from the s3 track.
  - **Use for same-area / same-surface work only, not same-spot (< 0.3 m).**
- Evidence: `results/20261011_session_registration/`.

### LiDAR "closest obstacle" was the operator walking behind the robot (2026-10-11)
- **What happened:** `build_trajectory_labels.py` `d_min_m` medians were 1.3–1.6 m even in open areas.
- **Cause:** in 78–92 % of scans the closest return above the ground lies BEHIND the robot (|bearing| > 90°), about
  0.5 m high: the person driving with the joystick. A single per-scan ground height also flags slopes and curbs.
- **Fix:** new column `d_min_front_m`: returns ahead only (x > 0), 0.25–2.5 m above the local ground. s1 median is now
  4.4 m (curbs, poles); `d_min_m` is kept for reproducibility.
- **Caveat:** on grass `d_min_front_m` stays about 1.3 m because tall grass counts. It measures vegetation there, not
  hard obstacles.
- Evidence: `results/20261011_outcome_labels/` (`run.sh`).

### Depth-derived camera roll had the wrong sign; front vs drone cannot be matched patch by patch (2026-10-11)
- **Roll sign:** `camera_mount_from_depth.py` computes roll as atan2(n_x, −n_y). The camera model
  (`front_camera_model.camera_pose`) uses the opposite sign: a mount roll of +2° gives −2° in that formula (checked
  numerically). The first DEPTH config therefore had roll +0.85°; it is now −0.85° (same sign as the homography
  estimate, −1.5°). The script stores −roll. The session registration paint check ran with the wrong roll (a 1.7°
  error, a few cm at 3.5 m; its conclusion is unchanged).
- **Pixel check** (`scripts/field/compare_front_drone_pixels.py`, GPU): the front ground view (3 m) vs the s3 drone
  mosaic over ±1 m shifts, for all 885 pairs.
  - A 1.5 m patch 3–5 m ahead covers only about 30 image rows, about 5 cm per row along the road, and is
    motion-blurred.
  - Plain asphalt and grass share no detail with the drone image (NCC ≈ 0 at every shift).
  - Where paint or edges exist, the views line up within about 0.05–0.3 m; with the old 0.50 m mount the mismatch is
    larger (≈ 0.6 m along the road).
  - Normalising by the local contrast amplifies noise; matching on grey alone misses yellow paint; paint-only matching
    is ambiguous along straight lines.
  - Strip-level matching (`strip_align_front_drone.py`, 15 m of stitched front views) shows the same structures in
    roughly the same place, but the stitched front strip is too smeared for a sharp peak.
- **Conclusion:** the front and drone patches show the same ground (verified by eye where features exist); a
  quantitative per-patch alignment check is not possible on most surfaces with this camera.
- Evidence: `results/20261011_front_drone_pixel_check/` (`EXPLAINED.jpg`, `SUMMARY.md`, `strips.md`).

### Field speed-loss label `dV_wheel` is a constant controller offset, not slip (2026-10-12)
- **What happened:** the outcome labels have a `dV_wheel` column (v_ref − wheel speed), which looks like the
  supervisor's speed-loss output ΔV.
- **Cause:** v_ref is the joystick command (0.60 m/s, normal-mode maximum) and the wheels settle at 0.54 m/s, so
  `dV_wheel` ≈ 0.06 m/s on every surface and session (median 0.060–0.065, p95 ≤ 0.067). Wheel odometry cannot see
  slip, and only one speed was driven.
- **How found:** summary of all four `*_segment_2p5m.csv` files while answering the supervisor's input/output
  questions.
- **Fix / rule:** do not train or report ΔV from `dV_wheel`. True ground speed needs the drone cone track (GPS is
  ±3.8 m); drive several speeds. Wheel-speed drops (e.g. 0.30 m/s at the top of the s3 R1M2 bank) are real speed
  drops but not slip.
- Evidence: `results/20261012_hill_bump_check/README.md`.

### Skid-steer slip is visible as a wheel-vs-gyro turn-rate gap (2026-10-12)
- **What:** the user pointed out that the Jackal is differential/skid-steer, so the two motor sides reveal slip.
- **How found:** per-side `measured_velocity` (50 Hz, rad/s; × 0.098 m) gives the wheel turn rate
  (v_R − v_L)/B_eff; fitted B_eff = 0.522 m against gyro gz (corr 0.75). On 251 straight s3 segments the gap correlates
  with motor energy (Spearman 0.81), not with Mz (0.11).
- **Use / limits:** a candidate speed-loss/slip label for turning slip; not validated, gyro bias and slope not removed;
  straight-line slip still needs the drone cone track. Do not use `dV_wheel` (see the entry above).
- Evidence: `results/20261012_skid_slip_check/README.md`.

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

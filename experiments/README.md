# experiments/ — raw captures and session records

This folder holds what the simulator (and, earlier, ROS/Gazebo runs) actually recorded: drone images,
Husky IMU and poses, and the records of the sessions that drove the routes. Nothing here is a result.
Datasets built from these captures are in `results/*_dataset*/` (see [../results/README.md](../results/README.md)),
and evaluations are in `results/`.

**Find a folder:** [INDEX.md](INDEX.md) has one row per folder: kind, environment, key numbers, gate
result, validity flags, whether the raw data is on this machine, and which `results/` folders use it.

## Kinds of folder and how they are named

| Pattern | Kind | Written by | What it is |
|---|---|---|---|
| `YYYYMMDD_HHMMSS_<tag>_capture/` | capture | `scripts/drive_straight_capture.py` (current) | one straight drive: drone images + Husky IMU + both poses |
| `YYYYMMDD_HHMMSS_YYYYMMDD_<session>_<NN>_<route>[_rev]_a<attempt>_capture/` | capture | `drive_straight_capture.py`, called by `scripts/run_route_session.py` | one route of a session. The session name contains its own date, so the date appears twice. `NN` = order in the session, `route` = route id (R01, YD2, SW4, ...), `_rev` = driven in the reverse direction, `a1`/`a2` = attempt |
| `YYYYMMDD_<session>_session/` | session | `scripts/run_route_session.py` | the plan and the per-run check results of one route session |
| `YYYYMMDD_<area>_survey/<id>/` | survey | `scripts/survey_topview.py` | 60 m top-down photo + depth used to plan routes |
| `YYYYMMDD_ue54_first_launch/`, `*_fab_editor/` | sim_start | launch helpers | Unreal launch / editor logs |
| `*_autonomous_avoid_capture/` | capture (legacy) | `scripts/autonomous_avoid_capture.py` | LiDAR obstacle-avoidance drives, 2026-09-19 to 09-21, on the Cesium city map (see the map note below). Legacy: see `docs/CODEBASE_MAP.md` |
| `*_human_teleop_capture/` | capture (legacy) | `scripts/record_human_drive.py` | a person drove the Husky, 2026-09-20 |
| `*_manual_boundary_capture/`, `*_manual_boundary2_capture/` | capture (legacy) | `scripts/record_manual_drive_capture.py --tag ...` | passive recording while a person drove, 2026-09-21 |
| `*_scripted_drive_capture/`, `*_hercules_real_capture/` ("real" = a genuine simulator run, not real-robot data) | capture (legacy) | an older scripted S-path drive (script not identified; unverified); `run_final_capture.sh` → `scripts/capture_recorder.py` | 2026-09-17 to 09-19 |
| `YYYYMMDDTHHMMSSZ_*` and dated topic folders without `_capture` (e.g. `20260914_field_desktop_validation`, `20260921_terrain_geometry`) | other | ROS 2 / Gazebo / field tooling | older ROS 2 / Gazebo / field-software experiment records, each with its own `experiment.md` or `README.md` |
| `aerial_demo/`, `dinov3_uav_demo/`, `wp5_evaluation/` | other | — | early demos and the WP5 map/route evaluation code (`wp5_evaluation/README.md`) |

Special names:

- **`*_INVALID_<reason>*`** — a run found to be invalid. It is renamed, not deleted, and must not be used.
  Example: `20260924_165818_ra03_test02_agl20_INVALID_no_imu_capture` has no IMU file;
  `20260924_154018_ue54_parity_INVALID_logger_abort_capture` is empty because the IMU logger refused to start
  (see `results/20260924_ue54_verification/RESULTS.md`).
- **`_GENUINE_STUCK_HUSKY_CAPTURES/`** — genuine (not fabricated) 2026-09-16/17 simulator recordings in which the Husky never moved. Kept as
  evidence of that bug; not usable (see its `README.md`).
- **`PROVENANCE_NOTE.md`** inside a capture — read it before using the capture
  (`20260921_023144_autonomous_avoid_capture` was started before the Husky was placed).
- The fabricated data of 2026-09-17 is **not** here: it is quarantined at the repository root in
  `_QUARANTINE_FABRICATED_DATA_20260917/` (see `AGENTS.md`, "Research Integrity"). It is not data.

Some capture folders are empty (for example `20260924_001302_..._cesium10b_01_R11_a2_capture`). They are starts
that never recorded anything; INDEX.md marks them `EMPTY`. INDEX.md also checks each Husky pose log: 15 legacy
captures (2026-09-19/20) moved less than 0.5 m, and `20260917_185425_hercules_real_capture` has a Husky x of
about −3.4 × 10²⁶ m (a physics blow-up). None of these can give labels.

## What a capture folder contains (current format, 2026-09-22 onward)

```
<stamp>_<tag>_capture/
  metadata.json            run settings and counts (below)
  clock_reference.txt      the shared simulator-clock origin t0_ns and which API stamps each stream
  capture_stdout.txt       console output of the driver (some runs only)
  check.json               gate check of this run (some runs only; below)
  parity.json              UE 5.2 vs 5.4 comparison (the two ue54_parity captures only)
  gate_result.json         early gate check format (20260923_212423_gate_test_capture only)
  Drone1/rgb/<t>.png       nadir camera images; the file name is the image time t in seconds
  Drone1/pose_world_frame.txt
  Husky1/imu.txt
  Husky1/pose_world_frame.txt
```

All three text streams are space-separated, one row per sample, six decimals, no header.

| File | Columns | Units / notes |
|---|---|---|
| `Husky1/imu.txt` | `t ax ay az gx gy gz` | `t` s; linear acceleration m/s² (`az` ≈ −9.8 at rest); angular velocity rad/s; from `getImuData()`. Written by `scripts/imu_logger.py`, a separate process. A row is written only when the sensor timestamp changes (~333 Hz), but the values change far less often: the simulated Husky kinematics update once per rendered frame: about 34–76 genuine updates/s in the logged runs. The importer rebuilds the IMU from the genuine changes (`docs/knowledge_base/data_pipeline.md`). |
| `Husky1/pose_world_frame.txt` | `t x y z qw qx qy qz` | `t` s; position m in NED (x north, y east, z **down**); orientation quaternion. From `getCarState().kinematics_estimated`, logged by `imu_logger.py` at `--pose-hz`. |
| `Drone1/pose_world_frame.txt` | `t x y z qw qx qy qz` | same layout; from `getMultirotorState()`, one row per image. |

**Time.** Every stream is stamped by the simulator clock and rebased by one origin:
`t = (simulator_ns − t0_ns) / 1e9`. `t0_ns` is in `clock_reference.txt` and `metadata.json`. No wall clock is
used and no stream is rebased to its own first sample.

**Frames.** Each vehicle's pose is relative to its **own** spawn point (AirSim per-vehicle origin). The drone
spawns 3 m north (+x) of and 1 m above the Husky, so its logged pose is offset by `spawn_offsets_ned`
(`Drone1: [3, 0, -1]`). The importer (`scripts/import_scripted_capture.py`) adds the offsets from the
capture's settings snapshot. Forgetting this misplaced every patch by ~3 m once:
`results/20260921_homography_alignment_check/RESULTS.md`.

### metadata.json (written by `drive_straight_capture.py`)

| Field | Meaning |
|---|---|
| `created` | capture stamp `YYYYMMDD_HHMMSS` |
| `drive_mode`, `human_teleop`, `note` | how the Husky was driven (`autonomous_straight_no_lidar`: heading hold, no LiDAR calls) |
| `ground_ned_z` | Husky's logged z at the start (ground-plane reference for the importer) |
| `clock`, `t0_ns`, `clock_reference` | clock source (`simulator`) and origin |
| `hover_agl_m`, `lead_m` | commanded drone height above the Husky's ground and lead ahead of it |
| `target_speed_m_s`, `throttle_kp`, `throttle_ki` | speed controller settings |
| `drone_control`, `drone_update_s`, `drone_vmax_m_s` | `glide_moveToPosition` = one smooth position command every `drone_update_s` |
| `reverse_at_m` | reverse point, 0 = none |
| `stuck` | `null`, or why the drive was stopped as stuck |
| `max_distance_m` | route length at which the drive stops |
| `heading_hold_deg` | held heading |
| `spawn_offsets_ned` | per-vehicle spawn offsets used to reconcile the two frames |
| `duration_s` | wall time of the drive |
| `frames`, `frames_with_husky_in_footprint` | images saved; images whose ground footprint contained the Husky |
| `imu_rows` | rows in `Husky1/imu.txt` (0 = no IMU: the run is unusable) |
| `usable_motion_s` | seconds of driving inside the speed/heading limits |

Older metadata (legacy captures) has other fields, for example `map`, `site_id`, `imu_samples` (polled rows,
including repeats), `imu_unique_hz`, `trimmed_to_clean_segment`, `avoid_events`.

**Map note.** The `map` field (older metadata) and `session.json` → `map` are fixed strings written by the
recording scripts, not read from the simulator. `scripts/autonomous_avoid_capture.py` always writes
`/Game/CityMap`; `record_human_drive.py`, `record_manual_drive_capture.py` and `run_route_session.py` always
write `/Game/CityMapCalibrated`. The WP5 write-ups (`results/20260920_wp5_three_way_comparison/RESULTS.md`,
`results/20260921_wp5_expanded_dataset/RESULTS.md`) say their autonomous-avoid captures were on
`/Game/CityMapCalibrated`, which contradicts those captures' metadata; which map was loaded is unverified.

### check.json and gates

`check.json` has the same keys as `check_run()` in `scripts/run_route_session.py` (`stuck`, `ground_speed`,
`reported_speed`, `tilt_p95`, `drone_agl_in_band`, `in_frame`, `imu_hz`, `imu_updates_per_s`, `frames`,
`imu_rows`, `travel_m`, `gate_failures`, gyro/accel statistics). How the two standalone `check.json` files of
2026-09-24 were first written is not recorded (unverified); the `ra01` one also has per-surface `segments`.
`scripts/check_capture.py` (new on 2026-09-25, from the toolkit work) writes this format and merges into an
existing `check.json`; it rewrote the `ra01` file in the working tree on 2026-09-25 (see
`results/20260924_ra01_test/README.md`). A run passes when `gate_failures` is empty. The gates (`session.json` → `gates`, plan `docs/plans/CESIUM_10RUN_TEST_PLAN.md`):

- not stuck; Husky in the image footprint in ≥ 90 % of frames;
- drone tilt p95 ≤ 10°; drone within ±30 % of `hover_agl_m` in ≥ 90 % of frames;
- ground speed from poses within ±10 % of the car-reported speed;
- ≥ 33 genuine IMU updates per second.

Session runs store the same result in `session.json` → `runs[]` instead of a `check.json`.

### Session and survey folders

- `*_session/`: `capture_settings.json` (AirSim `settings.json` snapshot used), `plan_grid.npz` (0.25 m
  planning grid from `scripts/plan_routes_from_topview.py`), `routes.json` / `round2_routes.json` (routes
  driven), `session.json` (git commit, map, launch mode, clock, gates, and one record per run with its checks,
  capture path and `result`), `session.log` (console log). `20260924_round2_session/survey_*/` holds per-area
  `plan_map.png` and `plan_grid.npz`.
- `*_survey/<id>/`: `top_scene.png` (nadir image from ~60 m), `top_depth.npy` (depth), `top_meta.json`
  (drone and Husky pose, measured altitude, tilt).

### Older captures (before 2026-09-22)

- No `clock_reference.txt`. According to `scripts/imu_logger.py`, the IMU was then rebased to its own first
  sample and the pose used another clock, so cross-stream timing of these captures is **not verified**
  (`docs/status/ISSUE_RESOLUTION_20260921.md`). INDEX.md flags them `no clock_reference.txt`.
- Extra files: `events.txt` (autonomous-avoid decisions: time, GO/REVERSE/ESCAPE, LiDAR point count),
  `Husky1/imu_raw_polled.txt` (human-teleop raw polls), `*.fulltake` and `Drone1/rgb_outside_segment/` (the
  full take kept by `scripts/trim_to_clean_segment.py` when the files were trimmed to a clean segment),
  `capture_settings.json`.
- Their datasets were built with the per-vehicle frame bug and are misregistered (see `results/README.md`).

## What is in git and what is local only

- **Local only:** the raw streams (images, `imu.txt`, pose files) of almost every capture — the folder is about 18 GB on disk. The
  legacy capture patterns and `_GENUINE_STUCK_HUSKY_CAPTURES/` are git-ignored (`.gitignore`). The raw streams
  of the current-format captures are *untracked but not ignored*: stage files by path and never run
  `git add experiments/`.
- **In git:** the record files (`metadata.json`, `clock_reference.txt`, `check.json`, `parity.json`,
  `capture_stdout.txt`, session files; commit `7a892d0`), the older ROS/field experiment records, and the three
  captures behind the WP5 splits (`20260920_202904`, `20260920_205044`, `20260920_210552`, images via Git LFS).
- INDEX.md shows, per folder, tracked files against files present and whether the raw streams are here.

## How to regenerate INDEX.md

```bash
python3 scripts/index_records.py            # rewrites experiments/INDEX.md and results/INDEX.md
python3 scripts/index_records.py --dry-run  # print only
```

System `python3`, standard library only; it reads files and runs `git ls-files`, and never touches the
simulator. Rerun it after adding, renaming or marking a folder. Exclusions that exist only in a write-up are
listed in `WRITEUP_FLAGS` inside the script; add one there when a write-up excludes a capture.

## Related

- Pipeline and entry points: [`docs/CODEBASE_MAP.md`](../docs/CODEBASE_MAP.md)
- Problems already solved (capture, simulator, data): [`docs/knowledge_base/`](../docs/knowledge_base/README.md)
- Current status and results: [`docs/status/PROJECT_STATUS_2026-09-24.md`](../docs/status/PROJECT_STATUS_2026-09-24.md)
- Test plans: `docs/plans/CESIUM_10RUN_TEST_PLAN.md`, `docs/plans/TESTING_PLAN_ROUND2.md`

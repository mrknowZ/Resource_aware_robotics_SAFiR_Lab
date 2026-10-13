# scripts/ — every script, grouped by job

This folder holds the command-line scripts of the project: start the HERCULES simulator, survey the
ground with the drone, plan routes, capture drives, check captures, build datasets, evaluate models and
draw figures. It also holds older scripts that are kept as a record but must not be used for new work.

Scripts are **not moved or renamed**, because they import each other by path and the knowledge base,
results and git history cite those paths.

**Everyday use:** the command `tools/rae` wraps the current scripts with the right interpreter and
safety checks, and prints the exact command it runs. See [`tools/README.md`](../tools/README.md) and
[`docs/USER_GUIDE.md`](../docs/USER_GUIDE.md) (recipes and troubleshooting).

New offline Jackal study (2026-10-12): `field/jackal_patch_study.py` via `rae jackal-study`
(prepare/train/report; GPU; outputs `datasets/<tag>/`, `results/<tag>/`, `models/<tag>/`).
`field/jackal_window_sensitivity.py` measures old versus corrected sensor intervals into a fresh
results directory; `field/label_times.py` keeps spatial image centres distinct from sensor midpoints.

Written 2026-09-25 from [`docs/audit/REPO_AUDIT_2026-09-25.md`](../docs/audit/REPO_AUDIT_2026-09-25.md)
(source-verified), with spot checks of the source. Also read
[`docs/CODEBASE_MAP.md`](../docs/CODEBASE_MAP.md) and [`docs/knowledge_base/`](../docs/knowledge_base/README.md).

---

## Read this first: dangerous old scripts

> **WARNING.** The scripts below are legacy. Do **not** run them unless you have read the source and
> know why you need them. `tools/rae` does not wrap any of them.

| # | Script | What goes wrong |
|---|---|---|
| A3 | `hercules_teleop.py` | **Publishes `/cmd_vel`.** `hercules_teleop.py` publishes `/cmd_vel` and `/drone/cmd_vel`. It cannot know whether a physical robot is listening. Never run it with a robot on the network. |
| A4 | `../setup/install_hercules.sh` | Runs **`git add .`** and commits. About 1.1 GB of untracked capture streams would be staged. |
| A5 | `../setup/build_hercules.sh` | **Rebuilds HERCULES.** A rebuild can drop the GFrameCounter kinematics guard; captures then look healthy and are worthless. After any build, verify the patch (see [`simulation/hercules/patches/README.md`](../simulation/hercules/patches/README.md)). |

Other scripts that **move vehicles in the simulator** (fine in simulation, but never while another
script drives): `drone_up.py`, `husky_turn.py`, `survey_topview.py`, `run_route_session.py`,
`drive_straight_capture.py`, `start_cesium_sim.py`, `ue54_parity_probe.py`,
`check_homography_alignment.py` (moves the drone). **Only one script may
drive the simulator at a time.**

---

## Interpreters

The interpreters are not interchangeable (import probes: audit §1, re-checked 2026-09-25).

| Code | Interpreter | Has | Lacks |
|---|---|---|---|
| **H** | `/home/holetown/hercules_ws/herculesvenv/bin/python` | `msgpackrpc` (the AirSim client), numpy 2.2.6, Pillow | scipy, torch, matplotlib |
| **T** | `.venv-terrain/bin/python` (repo root) | torch 2.10, torchvision, transformers 5.17, scipy 1.8, matplotlib 3.5, numpy 1.21.5 | `msgpackrpc` |
| **S** | system `/usr/bin/python3` | numpy 1.21.5, scipy, matplotlib, torch | transformers, torchvision, `msgpackrpc` |
| **P** | `python3` in a normal terminal = `~/ros2_env/bin/python3` (`~/.bashrc` activates it) | numpy 2.2.6, scipy 1.15, torch, torchvision, transformers 5.17 | matplotlib (import fails), `msgpackrpc` |
| any | any of the above | standard library, numpy, Pillow | — |
| G | `/home/holetown/.local/share/graphify-venv/bin/python` | Graphify | — |
| UE | Unreal editor Python (`py <file>` in the editor console, or `-ExecutePythonScript`) | `import unreal` | — |
| ROS | system python3 with `/opt/ros/humble/setup.bash` sourced | `rclpy` and ROS messages | — |

Rules of thumb:
- Anything that talks to the simulator → **H**.
- Figures (matplotlib) → **T**.
- Datasets and evaluation (`build_route_dataset.py`, `loro_cv.py`, `bootstrap_eval.py`) → **P**, the
  terminal's `python3` from `~/ros2_env`. The 2026-09-24 evaluations ran under it: their `config.json`
  files record numpy 2.2.6, which of the ML-capable interpreters only P has. `tools/rae` uses P for
  dataset, evaluation and bootstrap (override with `RAE_ML_PYTHON=...`). T also has torch and
  `transformers` but numpy 1.21.5; keep T for plotting.
- `ml/` modules are run from the repository root (`python -m ml.<package>.<module>`), often with
  `env -u PYTHONPATH` so the ROS `PYTHONPATH` does not leak in.

---

## 1. Capture and simulator — current

| File | What it does | Status | Interp. | Main output |
|---|---|---|---|---|
| `start_cesium_sim.py` | Starts Unreal **standalone** (`-game`) on a Cesium map. Uses slow motion (`slomo`) so the Husky lands on streamed ground, then recovers the drone. `--ue` and `--project` pick UE 5.2 (default) or 5.4. | current (pipeline step 1) | H | a running simulator; Unreal log at `--log` (required; its folder must exist) |
| `survey_topview.py` | Flies the drone to about 60 m over each `--point NAME:X:Y` and saves a nadir photo, depth and metadata. **Does not take off by itself**: run `drone_up.py` first. 2026-10-02: re-issues the move until within 1 m (the 20 s RPC timeout had cut far moves short); metadata `reached`, `miss_m`. | current (step 2) | H | `OUT/<name>/top_scene.png`, `top_depth.npy`, `top_meta.json` |
| `plan_routes_from_topview.py` | Turns one survey into a 0.25 m planning grid: obstacles, clearance, height, a colour-heuristic surface class. With `--routes` it checks candidate routes. | current (step 3) | T (or S/P). **Not H**: always imports scipy | `plan_map.png`, `plan_grid.npz`, `routes_checked.json` in the survey folder |
| `search_routes.py` | Samples 30 000 straight lines on `plan_grid.npz` and keeps clear, well-separated ones. | current (step 3) | any | routes JSON on stdout or `--out` |
| `run_route_session.py` | Session driver: for each route, place (`--placement teleport`) or drive to the start, turn, capture, check the gates, retry once. Holds the `Rig` class (`ensure_airborne`, `glide`, `rescue`) and `check_run` (the gates) that other tools reuse. | current (step 4) | H (children hard-coded to H) | `experiments/<session>_session/` (`session.json`, `session.log`, grid and routes copies) and one capture folder per run |
| `drive_straight_capture.py` | Drives the Husky straight with closed-loop throttle; the drone glides ahead; starts `imu_logger.py`. With `--waypoints FILE --path-name NAME` (2026-10-01) it follows a path instead (pure pursuit, `path_follow.py`) and stops at the path end; metadata.json then has a `path` block. Since 2026-10-01 (outcome plan Step 2) it always writes `Husky1/control.txt` (reference, throttle, effective brake, steering, speed, collisions per tick); `--lidar-hz` logs the LiDAR (`lidar_logger.py`); `--brake-kp` is a negative-throttle brake mode (holds the mean speed downhill but jolts: the HERCULES Husky has no gradual brake); `--stuck-s`. Defaults reproduce earlier captures. 2026-10-02: `--min-throttle`; the drone is closed onto its station with velocity commands after 6 s (5 "did not settle" failures in one session). 2026-10-03: `--gimbal` (software gimbal, see `gimbal.py`). | current | H | `experiments/<stamp>_<tag>_capture/` |
| `gimbal.py` | Software gimbal maths for the drone camera (E5, 2026-10-03): `gimbal_relative(q_body)` gives the camera's relative orientation that keeps it nadir with the drone's yaw; `optical_axis_tilt_deg`. Used by `drive_straight_capture.py --gimbal` / `tt_capture_run.py --gimbal`, which also log the render-time camera pose (`Drone1/camera_pose.txt`, Drone1-local NED). Tests `tests/test_gimbal.py`. | current (2026-10-03) | any | none (module) |
| `path_follow.py` | Pure-pursuit path follower used by `drive_straight_capture.py --waypoints` (plain math; tests in `tests/test_path_follow.py`). | current (2026-10-01) | any | none (module) |
| `drive_control.py` | Pure control helpers of `drive_straight_capture.py`: `speed_command` (PI throttle; optional negative-throttle brake mode, never exactly 0 throttle in that mode) and `lane_reference` (reference point and cross-track error). Tests in `tests/test_drive_control.py`. | current (2026-10-01) | any | none (module) |
| `lidar_logger.py` | **SIMULATION ONLY.** Husky LiDAR in its own process (started by `drive_straight_capture.py --lidar-hz`): `Husky1/lidar/<t>.npy` (zero padding dropped), `lidar_pose.txt`, `lidar_info.json`. Points are in the sensor frame turning with the vehicle; the API pose is all zeros. | current (2026-10-01) | H | `<capture>/Husky1/lidar/` |
| `tt_capture_run.py` | One test-track run: place the Husky (`Rig.place`), `rae capture`, strips crossed, `rae check --segments`, `route.json`. Lane mode (`--lane-e --direction`) or path mode (`--waypoints drive_plan.json --path-name NAME`, 2026-10-01; `--steer-kp`, `--lookahead` pass-through — use 3.0 and 3 m for curved paths). **Simulation only.** 2026-10-02: lane ends from the layout (strip extent ± 1.5 m); `--direction east` or `west` with `--lane-n` (second test location). | current | H | the capture folder (+ `route.json`, `check.json`) |
| `imu_logger.py` | IMU and pose logger in its **own process**, on the simulator clock, with a shared `--t0-ns` origin; safe on SIGTERM. | current (child) | H | files named by its arguments, inside the capture |
| `front_camera_logger.py` | **Simulation only.** Husky front-camera frames (2 Hz) in its own process, with the camera pose from the same ImageResponse (`front_rgb/<t>.png`, `front_camera_pose.txt`, `front_camera_info.json`). Started by `drive_straight_capture.py --front-hz` (BEV branch, 2026-10-01). | current | H | inside the capture's `Husky1/` |
| `ue54_parity_probe.py` | Repeats a 5.2 reference run on 5.4 and compares the kinematics guard, gates and gyro. | current (UE 5.4 port check) | H | `parity.json` next to the new capture |

## 2. User tools (wrapped by `tools/rae`)

The first five were added on 2026-09-25 by the toolkit builder. Each is built from existing functions,
not new logic.

| File | What it does | Status | Interp. | Main output | `rae` command |
|---|---|---|---|---|---|
| `sim_status.py` | **Read-only** snapshot: running Unreal processes (editor or standalone), RPC ports 41451/41452, vehicle list, Husky pose, heading and speed, drone pose, tilt and height above the Husky. Getter calls only, 5 s timeout. `--json` for machines. | current (new) | H | stdout | `rae status` |
| `drone_up.py` | **Simulation only; moves the drone.** Gets the drone airborne (`Rig.ensure_airborne`) and glides it to `--agl` m (5–60, default 10) above and `--lead` m ahead of the Husky. | current (new) | H | none | `rae drone up` |
| `husky_turn.py` | **Simulation only; moves the Husky.** Turns the Husky in place to a heading by re-placing it 0.3 m higher at the same position (`Rig.rescue`), then checks that it rests and did not fall through the world. Refuses if the Husky is moving. Heading: degrees, north 0, east 90. Negative headings need `--`: `husky_turn.py -- -48.2`. | current (new) | H | none | `rae husky turn` |
| `check_capture.py` | **Offline.** Checks one capture: the same gates as the route sessions (`run_route_session.check_run`), gyro statistics, and optionally Mz per distance segment (`--segments 1:7,9:21`, `--window-m 2`). | current (new) | H (imports `run_route_session`, which needs `msgpackrpc`; no connection is opened) | inside the capture: `check.json` if none exists yet; otherwise **`check_<YYYYmmdd_HHMMSS>.json`** — an existing `check.json` is a record and is never overwritten unless `--overwrite` is given. `--no-write` prints only | `rae check` |
| `index_records.py` | Rebuilds the Markdown indexes of `experiments/` and `results/` from files on disk. Deterministic; unknown values shown as "unknown". | current (new) | S (standard library) | `experiments/INDEX.md`, `results/INDEX.md` (`--dry-run` prints) | `rae index` |
| `unreal_launcher.sh` | Menu to open the UE 5.4 or 5.2 editor on our project, or a project browser. Refuses a project that is already open; warns if RPC is live. App menu entry "Unreal Launcher". | current (2026-09-24) | bash | `~/hercules_ws/launcher_logs/` | `rae unreal` |
| `build_knowledge_graph.py` | Offline Graphify build of the code graph; `--check` reports whether it is current. | current | G | `graphify-out/` | `rae graph` |
| `ask_local.py` | Asks the local Ollama model (`127.0.0.1:11434`) a question, optionally about files or logs. | current helper | any (stdlib) | stdout | — |

## 3. Data pipeline

| File | What it does | Status | Interp. | Main output |
|---|---|---|---|---|
| `build_route_dataset.py` | (2026-10-01: `--patch-m`, `--spacing-m`; defaults 5.0 m / 1.0 m unchanged; `positive_control_pipeline.py` passes them through.) Preflight and import of each capture (IMU rebuilt from genuine updates at 100 Hz), one combined build (5 m patches, 1–15 Hz band), then acceptance checks. Template config hard-coded: `results/20260921_dataset_rebuild_corrected/build_config.json`. Nothing here trains. | current (step 5) | **P** (what `rae` uses; children run with `sys.executable`). T or S also import it (numpy, Pillow) | `OUT/{staging,imports,dataset,logs}/`, `build_config.json`, `acceptance.json`; `OUT` should be `datasets/<name>/` |
| `build_front_dataset.py` | Ground-camera (BEV) twin of a `build_route_dataset.py` dataset: same runs, poses, IMU and labels; front-camera frames with one BEV homography each (`ml/aerial_features/front_bev.py`); same pipeline. Same patch ids as the drone dataset (pair by `patch_id`). | current (2026-10-01) | P | `OUT/build_config.json`, `front_settings.json`, `dataset/` |
| `pair_view_datasets.py` | Keeps exactly the patch ids present in a drone dataset and its front twin; both get the drone labels (smoothing differences reported in `pairing.json`). | current (2026-10-01) | any | `datasets/<drone_out>/`, `datasets/<front_out>/` |
| `compare_views.py` | Drone vs front-camera evaluation on identical samples: per model RMSE of each view, front − drone with a paired cluster bootstrap by run, the paper's improvement %, per surface; `--registration --max-frame-err-m` for the well-registered drone subset. | current (2026-10-01) | P | `<out>/view_comparison.json`, `VIEW_COMPARISON.md` |
| `import_scripted_capture.py` | Adapter that stages a capture for the unmodified `ml.aerial_features.hercules_import`: adds each vehicle's spawn offset and rebases the ground plane. `--domain synthetic` only. | current (child of the above) | P (inherits the parent's `sys.executable`) | staged folder and import folder (`poses.csv`, `imu.csv`, `run_manifest.json`) |
| `make_area_holdout_dataset.py` | Copies a dataset and relabels `run_id`/`site_id` with area ids, so `loro_cv.py` holds out whole areas. Refuses to overwrite. | current | any | a new dataset folder |

Older IMU clean-up scripts are listed under Legacy (section 7).

## 4. Evaluation and figures

| File | What it does | Status | Interp. | Main output |
|---|---|---|---|---|
| `loro_cv.py` | Leave-one-run-out cross-validation of ResNet18, DINOv2 and DINOv3 (`--models`), with `--ridge` for the colour baseline, a frozen `protocol.json` and complete-coverage checks. Needs a fresh output folder. | current (step 6) | **P** (used for the 2026-09-24 runs; what `rae` uses). T also works; S lacks `transformers` | `results/<name>/fold_*`, `loro_summary.json`, `protocol.json` |
| `colour_ridge_baseline.py` | Ridge regression on 7 colour statistics: the floor a deep model must beat. Called by `loro_cv.py --ridge`. | current | any | one JSON per fold |
| `bootstrap_eval.py` | Cluster bootstrap by run: each model's RMSE/MAE minus the constant predictor's, with 95 % intervals. | current | **P** (what `rae` uses; numpy only) | `bootstrap_summary.json`, `BOOTSTRAP.md` in the evaluation folder |
| `split_cv.py` | Same trainers and checks as `loro_cv.py`, but over EXPLICIT train/val/test run sets (strict spatial splits, transfer between tracks). `--folds FOLDS_JSON`. | current (2026-09-26) | **P** | `results/<name>/fold_*`, `split_summary.json`, `protocol.json` |
| `pc_eval_report.py` | Detailed report for one finished evaluation: surface-type oracle and a position-only baseline on the same folds, paired model differences, per-fold, per-surface, registration subset, all with cluster-bootstrap CIs. Run after `bootstrap_eval.py`. | current (2026-09-26) | **P** | `report.json`, `REPORT.md` in the evaluation folder |
| `build_costmap.py` | Cost map from nadir drone frames with a trained checkpoint (ResNet18/DINOv2/DINOv3): overlapping 5 m patches, overlap averaging, Dijkstra paths for several distance weights, scores against a strip layout and measured labels. Uses `ml/costmap/`. | current (2026-09-30) | **P** (torch); figures under T | `<out>/<model>/` `costmap.npz`, `patches.json`, `plans.json`, `map_scores.json` |
| `plan_drive_paths.py` | Drivable test paths on a cost map: blocks obstacles from the survey depth (tall > 1 m, or > 0.4 m and steeper than 45°; frames must agree; 1.5 m margin), the fence zone and unmapped cells, then plans straight vs Dijkstra and writes waypoints. 2026-10-02: repeatable `--no-go N0 SLOPE E0 SIDE`, `--no-fence` (fences of another site). | current (2026-10-01) | T | `<out>/drive_plan.json`, `obstacles.npz`, `drive_plan.png` |
| `analyze_drive_test.py` | **Offline.** Measured Mz in 3 m windows along cost-map test drives (same method as `check_capture.py`), region and predicted Mz per window, totals per drive. | current (2026-10-01) | H (imports `check_capture`) | `<out>/drive_test_summary.json`, `DRIVES.md` |
| `trajectory_outcomes.py` | **Offline.** Outcome labels of driven trajectories (trajectory-outcome plan, Step 1): 2.5 m windows of driven distance with time, speed ratio and ΔV, speed dips, Mz, Mω, tilt, tracking error, surface and phase; per drive length, time, nominal time, time lost, stalled or completed. No speed gates. `--summary`: per-surface cluster bootstrap by drive. Tests in `tests/test_trajectory_outcomes.py`. | current (2026-10-01) | H (imports `check_capture`; pure functions any) | `<out>/segments.csv`, `drives.csv`, `outcomes.json`, `by_surface.json`, `OUTCOMES.md` |
| `trajectory_test.py` | **Offline.** Held-out trajectory-outcome test (results/20261006_trajectory_test): `refs` (reference polylines + per-seed plans), `run` (ridge heads, pre-drive predictions, scores vs baselines, geometric area/d_min rule; `--area-label known --area-known-json <validate --every 1>` scores area on the survey region), `reach-plans` (DIAGNOSTIC, post-drive: references cut at the reached distance; `run` needs `--allow-post-drive-geometry`). Tests in `tests/test_trajectory_test_area.py`; notes `results/20261006_area_definition/README.md`. | current (2026-10-06) | ros2_env (numpy) | `<out>/scores.json`, `predictions.csv`; `reach_plan_seed*.json` |
| `pc_compare_evals.py` | Paired comparison of two evaluations of the same test samples (e.g. transfer vs within-track). | current (2026-09-26) | **P** | one JSON |
| `pc_linear_probe.py` | DIAGNOSTIC: frozen ResNet18/DINOv2/DINOv3 features, standardised, closed-form ridge (penalty on validation runs). Takes the optimiser out of a backbone comparison. | current (2026-09-26) | **P** | `probe_summary.json`, `PROBE.md` |
| `pc_patch_overlap.py` | Ground overlap of test patches with training patches per split (spatial-leakage check). | current (2026-09-26) | **P** | one JSON |
| `pc_registration_check.py`, `pc_exclude_samples.py` | Husky bumper as fiducial on patch-source frames (registration error, robot-in-patch flags); derive a `_clean` dataset without the flagged samples. | current (2026-09-26) | **P** | `registration_<name>.json`; `datasets/<name>_clean/` |
| `pc_merge_datasets.py`, `pc_contact_sheet.py`, `pc_figures.py` | Merge positive-control datasets (transfer split container); contact sheet of all patches; figures for `results/20260926_positive_control_eval/`. | current (2026-09-26) | merge **P**; contact sheet and figures **T** | `datasets/<name>/`; JPG/PNG |
| `plot_round_results.py` | Three figures for the 2026-09-24 Cesium rounds. Input paths are **hard-coded** to `results/20260924_*`. | current (for those results) | **T** (matplotlib) | 3 PNGs in the given folder (used: `results/20260924_figures/`) |
| `plot_wp5_comparison.py` | Figures for the 2026-09-20 WP5 three-way comparison. | one-off (historical) | T | `results/20260920_wp5_three_way_comparison/figures/` |
| `plot_wp5_expanded.py` | Figures for the 2026-09-21 expanded WP5 comparison (167 samples, 3 seeds). | one-off (historical) | T | `results/20260921_wp5_expanded_dataset/figures/` |

## 5. Verification and diagnostics

| File | What it does | Status | Interp. | Main output |
|---|---|---|---|---|
| `check_homography_alignment.py` | Uses the Husky as a fiducial to check the aerial-patch homography. **Moves the drone** (`--goto-lead`). | current verification tool | H | `--out` (default `results/20260921_homography_alignment_check/`) |
| `overlay_labels_on_frames.py` | Draws the measured roughness (Mz) onto aerial frames for a human to inspect. | current verification tool | any | `outdir/*.png` |
| `drive_coach.py` | Read-only live feedback: does the current human driving produce valid samples? | dormant (manual-drive era, 2026-09-20) | H | stdout |
| `resource_dashboard.py` | Local web dashboard on port 8760. Polls RPC at 20 Hz by default; its own docstring warns of IMU contention. Do not run during captures. | dormant (2026-09-21) | H | web page |
| `check_states.py` | Prints both vehicles' poses and collision state (read-only; no arguments). | one-off | H | stdout |

## 6. Field (Jackal) and ROS

Field evaluation needs separate approval (AGENTS.md). These tools are passive unless stated.

| File | What it does | Status | Interp. | Main output |
|---|---|---|---|---|
| `field/record_outdoor.py` | Passive ROS 2 recorder: `describe`, `preflight`, `record`, `audit`. Never commands motion. See [`field/README.md`](field/README.md). | current for field work (dormant) | ROS | `rosbags/<stamp>_<scenario>/` and a JSON report |
| `record_jackal_outdoor.sh` | Wrapper: `record_outdoor.py record --scenario SCENARIO --output-base OUTPUT_BASE`. | current (field) | bash, then ROS | same |
| `field/collect_stationary_diagnostics.sh` | Read-only `ros2` CLI snapshots, 8 s timeout each, into a new folder. | current (field) | bash + ROS | `NEW_OUTPUT_DIRECTORY/*.txt` |
| `hercules_teleop.py` | ROS keyboard teleop for the old ROS-bridge path. **Publishes `/cmd_vel`** (A3). | legacy | ROS | ROS topics |


### Real Jackal + drone pipeline (sessions 1–3, 2026-09-26 … 10-11)

Every script in `scripts/field/`, grouped by job. Descriptions are the first sentence of each script's own docstring
(generated 2026-10-11; regenerate when scripts are added). Interpreter: `.venv-terrain/bin/python` unless the
script says ROS (`source /opt/ros/humble/setup.bash`). Outputs and results: see each script's docstring and
`results/INDEX.md`. Field-session protocols: `docs/field/`.
### 6.1 Recording, import and raw decoding

| File | What it does | Status | Added |
|---|---|---|---|
| `field/collect_stationary_diagnostics.sh` | Read-only field diagnostics. | current (sessions 1-2) | 2026-09-20 |
| `field/convert_velodyne_packets.sh` | Convert recorded VLP-16 packets (velodyne_msgs/VelodyneScan) of a session bag to point clouds with the OFFICIAL velodyne_pointcloud transform node + the VLP16 calibration | current (sessions 1-2) | 2026-10-04 |
| `field/decode_velodyne_scans.py` | Decode recorded VLP-16 packets (velodyne_msgs/VelodyneScan in an MCAP bag) straight to point clouds, without the ROS transform node and its full-size intermediate bag. | current | 2026-10-11 |
| `field/extract_color_frames.py` | Index the D435 compressed colour frames of a session bag (frame, t_bag, t) and save the JPEGs that fall inside the given windows (bytes as recorded, no re-encoding). | current (sessions 1-2) | 2026-10-07 |
| `field/extract_depth_frames.py` | Extract D435 depth frames (compressedDepth, 16UC1 PNG) from a session MCAP bag, every --every-th message. | current | 2026-10-11 |
| `field/extract_dji_telemetry.py` | Per-frame telemetry of a DJI MP4 (Mini 5 Pro, `djmd` track, dvtm_Mini5Pro.proto) → CSV. | current | 2026-10-09 |
| `field/extract_outdoor_session.py` | Extract a clean, analysis-ready dataset from a Jackal outdoor MCAP session (read-only on the bag). | current (sessions 1-2) | 2026-09-28 |
| `field/extract_points_npz.py` | PointCloud2 bag (from convert_velodyne_packets.sh) -> lidar_index.csv + lidar_npz/<t>.npz (xyz, intensity), the session-1 clean_v1 format. | current (sessions 1-2) | 2026-10-04 |
| `field/extract_session_light.py` | Read-only light extract of a session bag: odom (10 Hz), cmd_vel, power, BMS, IMU tilt (10 Hz) -> CSV. | current (sessions 1-2) | 2026-10-04 |
| `field/field_dashboard.py` | Passive outdoor field dashboard (read-only ROS subscriptions + local HTTP page). | current (sessions 1-2) | 2026-09-28 |
| `field/record_outdoor.py` | Passive ROS 2 field capture: discover, sample, record and audit. | current (sessions 1-2) | 2026-09-21 |

### 6.2 Drone video → patches

| File | What it does | Status | Added |
|---|---|---|---|
| `field/align_drone_robot_clock.py` | Clock offset drone video → robot, from the robot's own turns. | current | 2026-10-09 |
| `field/build_drone_patch_dataset.py` | Assemble a REAL drone-patch dataset (dataset.json, schema 1, domain "real") from cut_drone_patches.py views and build_trajectory_labels.py labels, in the format the train | current | 2026-10-09 |
| `field/build_odom_mosaic.py` | Stitch a drone video into a top-down map in the robot's ODOMETRY frame (one recording). | current | 2026-10-09 |
| `field/cut_drone_patches.py` | Cut drone-video patches for real Jackal label patches. | current | 2026-10-09 |
| `field/cut_mosaic_patches.py` | Drone "prior map" patches for every session from the s3 drone mosaics. | current | 2026-10-11 |
| `field/drone_dem.py` | Height map in the robot's odometry frame from a COLMAP drone reconstruction + per-patch geometry + gate A. | current | 2026-10-10 |
| `field/drone_fixture.py` | SYNTHETIC FIXTURE (domain="fixture") for testing scripts/field/drone_lane.py and process_drone_video.py. | legacy (superseded by the 2026-10-08 pipeline) | 2026-10-10 |
| `field/drone_flow_geometry.py` | Terrain slope per label patch from a REAL drone video, on the GPU (PROTOCOL.md Addendum E, part A; replaces the CPU COLMAP mapping at the user's request 2026-10-10). | current | 2026-10-10 |
| `field/drone_lane.py` | Drone nadir video -> lane frame: time sync, marker (cone) registration, robot track, true speed, slip, patches. | legacy (superseded by the 2026-10-08 pipeline) | 2026-10-10 |
| `field/drone_patch_report.py` | Gate report for a finished paper_protocol_cv.py run on a REAL drone-patch dataset (results/20261008_jackal_s3_drone_patches/PROTOCOL.md). | current | 2026-10-09 |
| `field/drone_sfm.py` | COLMAP structure-from-motion on a REAL drone video (PROTOCOL.md Addendum E, part A). | current | 2026-10-10 |
| `field/process_drone_video.py` | Process a drone NADIR video of a marked lane (field session 3) into robot-clock true speed, slip and aerial patches. | legacy (superseded by the 2026-10-08 pipeline) | 2026-10-10 |
| `field/screen_people_in_views.py` | Exclude drone-patch views whose ground footprint overlaps a PERSON in the full source frame. | current | 2026-10-09 |
| `field/track_robot_in_drone_video.py` | Find the Jackal in a drone video and track the ground between frames. | current | 2026-10-09 |
| `field/verify_robot_track.py` | Per-frame check of the robot's position and heading in a drone video against wheel odometry. | current | 2026-10-09 |

### 6.3 Labels and verification

| File | What it does | Status | Added |
|---|---|---|---|
| `field/build_outdoor_patch_labels.py` | Per-patch terrain labels (Fortin et al. | current (sessions 1-2) | 2026-10-04 |
| `field/build_trajectory_labels.py` | Trajectory-cost labels from a REAL Jackal outdoor session (supervisor's input/output list, docs/field/PAPER_INPUTS_OUTPUTS.md), per 1.5 m patch (Fortin et al.) and per 2. | current (sessions 1-2) | 2026-10-04 |
| `field/make_block_folds.py` | Strict folds for paper_protocol_cv.py --folds-json from a dataset's spatial blocks (site_id). | current | 2026-10-09 |
| `field/make_verification_exclusions.py` | Turn session-3 verification outputs into the v3 exclusion and surface-override files (PROTOCOL.md Addendum B). | current | 2026-10-09 |
| `field/verify_label_windows.py` | Check EVERY label reading (build_trajectory_labels.py patch CSV) against the raw robot signals in its window. | current | 2026-10-09 |

### 6.4 Front camera (D435)

| File | What it does | Status | Added |
|---|---|---|---|
| `field/build_front_session_dataset.py` | Front-camera (D435 BEV) dataset for ONE session without drone video (PROTOCOL.md Addendum H / H1). | current | 2026-10-11 |
| `field/build_fused_view_dataset.py` | Fused drone / front-camera dataset (PROTOCOL.md Addendum E, B2). | current | 2026-10-10 |
| `field/build_paired_view_datasets.py` | Paired drone / front-camera datasets for the paper's Table I (REAL data). | current | 2026-10-09 |
| `field/calibrate_front_camera.py` | Estimate the D435 mounting pose on the Jackal from the drone map (the mount was never recorded). | superseded by `camera_mount_from_depth.py` (drone-map matching was not identifiable) | 2026-10-09 |
| `field/calibrate_front_camera_motion.py` | Estimate the D435 height and tilt from its own ground motion + odometry (plane-induced homography). | superseded by `camera_mount_from_depth.py` | 2026-10-09 |
| `field/camera_mount_from_depth.py` | Front-camera (D435) mount from its own depth stream: height above the ground and tilt, per session. | current | 2026-10-11 |
| `field/check_front_camera_calibration.py` | Validate one or more D435 mount calibrations on REAL session-3 frames (read-only; nothing is modified). | diagnostic | 2026-10-11 |
| `field/compare_front_drone_pixels.py` | Pixel-by-pixel check: is the FRONT-camera patch the same ground as the DRONE patch? | diagnostic (per-patch matching limited, see EXPLAINED.jpg) | 2026-10-11 |
| `field/cut_front_camera_patches.py` | Front-camera (UGV, D435) bird's-eye-view patches at the SAME ground spots as the drone patches. | current | 2026-10-09 |
| `field/estimate_camera_mount.py` | Estimate the D435 mount (height, pitch, roll) of ONE session from its own straight-drive frames, by decomposing the ground-plane homography between frames 0.4 s apart (me | current (cross-check of the depth mount) | 2026-10-11 |
| `field/front_camera_model.py` | D435 colour-camera mount model for the Jackal (shared by the BEV patch cutter and the calibration check). | current | 2026-10-11 |
| `field/strip_align_front_drone.py` | Front camera vs drone over STRIPS: is the front bird's-eye view where we think it is? | diagnostic | 2026-10-11 |

### 6.5 LiDAR and session registration

| File | What it does | Status | Added |
|---|---|---|---|
| `field/build_lidar_patch_features.py` | Extract PRE-TRAVERSAL VLP-16 geometry at saved 1.5 m Jackal patch locations. | current | 2026-10-11 |
| `field/check_registration_bev.py` | Ground-level check of the LiDAR session registration: s1 front-camera bird's-eye view vs the s3 drone mosaic. | diagnostic | 2026-10-11 |
| `field/lidar_baseline_eval.py` | C3 evaluation (PROTOCOL.md Addendum H): LiDAR geometry -> Mz (and Mω, secondary), REAL Jackal. | current | 2026-10-11 |
| `field/lidar_patch_features.py` | C3: LiDAR geometry features per label patch, from scans taken BEFORE the robot reaches the patch (look-ahead), so they are pre-drive inputs. | current | 2026-10-11 |
| `field/refine_registration_paint.py` | Refine the s1 → s3 R1 LiDAR registration per window with ROAD PAINT seen by the s1 front camera and the s3 drone mosaic. | kept for the record — did not work (knowledge base 2026-10-11) | 2026-10-11 |
| `field/register_sessions_lidar.py` | Register session-1/2 drives into a session-3 odometry frame with the VLP-16 LiDAR. | current | 2026-10-11 |

### 6.6 Data audit and inspection

| File | What it does | Status | Added |
|---|---|---|---|
| `field/annotate_frames.py` | Every frame of the session-3 videos, annotated, so a person can see where each patch comes from. | current | 2026-10-11 |
| `field/audit_camera_imu_lag.py` | Data audit, part B: is the D435 colour frame stamp in time with the robot? | current | 2026-10-11 |
| `field/audit_sites_driving.py` | Data audit, part C: where each session drove, how, and whether the label scale agrees. | current | 2026-10-11 |
| `field/audit_stream_timing.py` | Data audit, part A: timing of every recorded stream, per recording. | current | 2026-10-11 |
| `field/energy_audit.py` | C4 energy telemetry audit for the REAL Jackal j100_0751 (closing plan, 2026-10-11). | current | 2026-10-11 |

### 6.7 Evaluation, routes, figures

| File | What it does | Status | Added |
|---|---|---|---|
| `field/analyze_outdoor_session.py` | Analyse a cleaned outdoor session (output of extract_outdoor_session.py tables). | current (sessions 1-2) | 2026-09-28 |
| `field/bag_signal_audit.py` | Read-only signal audit of a Jackal rosbag2 (sqlite3): per-topic header rates, gaps and header-vs-recording offsets; IMU stationary statistics and acc-z power by band; Bat | current (sessions 1-2) | 2026-09-28 |
| `field/bag_tf_dump.py` | Read-only dump of every distinct TF edge (tf and tf_static) in a rosbag2. | current (sessions 1-2) | 2026-09-28 |
| `field/build_prior_map_dataset.py` | Prior-map dataset v5: s3 drone-mosaic patches + robot labels from all three sessions. | current | 2026-10-11 |
| `field/check_outdoor_tables.py` | Independent read-only checks on clean_v1 tables of bag 20260926T175216Z_s1_lane20m_passes (numpy only). | current (sessions 1-2) | 2026-10-04 |
| `field/compare_real_sim_labels.py` | Compare REAL Jackal patch labels (build_outdoor_patch_labels.py) with the SIMULATION labels of the Fortin reproduction (HERCULES Husky on spawned rock/gravel/smooth strip | current (sessions 1-2) | 2026-10-04 |
| `field/compare_sessions.py` | Grass (session 2) vs asphalt (session 1) label comparison, separating the slope (out vs back) from the surface. | current (sessions 1-2) | 2026-10-04 |
| `field/eval_prior_map.py` | Evaluate the prior-map cross-day test (PROTOCOL.md Addendum I). | current | 2026-10-11 |
| `field/lane_drive_operator.py` | Operator-started straight lane pass for the Jackal (HUMAN MUST START AND SUPERVISE). | current (sessions 1-2) | 2026-09-28 |
| `field/multiobjective_drone_routes.py` | Choose ONE route on a drone image by trading off Mz, Mω and motor energy: candidates, Pareto set, mission profiles (REAL, offline). | current | 2026-10-12 |
| `field/planner_eval_cross_day.py` | Offline planner evaluation with MEASURED outcomes from other days (closing plan 3.4). | current | 2026-10-11 |
| `field/predict_unseen_drone_frames.py` | Run the deployed real-data ResNet18 models on frames of an unseen drone video (no labels); overlays per frame; robot box filled with neighbouring ground. | current | 2026-10-13 |
| `field/real_costmap_routes.py` | Predicted-vibration cost map along a REAL drone-surveyed corridor + least-cost vs shortest routes (offline only). | current | 2026-10-09 |
| `field/route_level_prior_map.py` | Route-level outcomes with the drone PRIOR MAP (Addendum I, route part). | current | 2026-10-11 |
| `field/route_sheet.py` | C5 route sheet: P0 (shortest) vs P2 (drone-prior, lowest predicted vibration) on a session-3 corridor, after the OFFLINE SAFETY GATE of PROTOCOL.md Addendum G. | current | 2026-10-11 |
| `field/s3_fusion_sensitivity_report.py` | Addendum E results: (B1) ensemble of drone + front predictions, (B2) fused drone/front input, (C) camera-mount sensitivity. | current | 2026-10-10 |
| `field/s3_result_figures.py` | Scores table + figures for the REAL session-3 drone-patch results (v3, PROTOCOL.md Addendum B). | current | 2026-10-09 |
| `field/s3_route_figure.py` | Paper-Fig.-5-style figure for one REAL session-3 corridor: drone map, predicted cost maps (Mz, Mω, Mp) with the shortest route and each metric's least-cost route, plus a  | current | 2026-10-10 |
| `field/s3_route_level_and_slope.py` | PROTOCOL.md Addendum F, parts 2 and 3 (REAL session-3 data). | current | 2026-10-10 |
| `field/s3_table1_report.py` | Paper Table I / Fig. | current | 2026-10-10 |

## 7. Removed 2026-10-13 (legacy, broken and one-off)

These were removed from the tree to keep the code base small. They were CityMap/Cesium-era capture tools,
launchers that overwrote `~/Documents/AirSim/settings.json` or `pkill -9`'d every editor, `/cmd_vel` publishers,
scripts that rewrote capture files in place, broken one-offs, the `hercules_diagnostics/` editor scripts and the
`sync_to_jackal.sh` whole-repository rsync. Old WORKLOGs and results still cite them; that is history.

Recover any of them with `git checkout pre-cleanup-20261013 -- <path>` (the pre-clean-up `scripts/README.md`
describes each one and its hazard).

Scripts: `run_uav_husky_simulation.sh` (here and at the root), `clean_all_hercules.sh`, `clean_start_hercules.sh`, `hold_until_cesium_ground.py`, `pin_until_ground.py`, `autonomous_avoid_capture.py`, `hercules_obstacle_avoid_drive.py`, `reactive_nav.py`, `run_corridor_session.py`, `capture_landscape_runs.py`, `telemetry_dashboard.py`, `record_human_drive.py`, `record_manual_drive_capture.py`, `capture_recorder.py`, `spawn_guard.py`, `hercules_preflight_clear_spawn.py`, `trim_to_clean_segment.py`, `split_capture_clean_segments.py`, `dedupe_imu.py`, `run_cesium_cold_test.py`, `test_husky_physics.py`, `setup_forest_environment.py`, `build_forest_map.sh`, `hercules_diagnostics/`, `sync_to_jackal.sh`.
Repository root: `run_capture.sh`, `run_final_capture.sh`, `start_hercules.sh`, `start_forest_simulation.sh`,
`start_rviz.sh`, and the empty `features/` placeholder.

Still current although once listed here: `run_australia_simulation.sh` (start RA01, see §1) and `drone_follow.py`
(the follower it starts).

## 8. One-off demos

| File | What it does | Status | Interp. | Output / note |
|---|---|---|---|---|
| `aerial_demo/` | One ROS frame → frozen DINOv2 tokens → PCA, k-means, synthetic costs. See [its README](aerial_demo/README.md). Imported by `ml/dinov2/features.py`. | one-off demo | ROS + T | `experiments/aerial_demo/` |
| `dinov3_demo/` | Frozen DINOv3 tokens and PCA on one UAV image. See [its README](dinov3_demo/README.md). Imported by the week-8 figure scripts. | one-off demo | T | `experiments/dinov3_uav_demo/results/` |

## 9. Tests

| Folder | What it tests | Command (from the repository root) |
|---|---|---|
| [`tests/`](tests/README.md) | Research-integrity guards of `loro_cv.py` and `import_scripted_capture.py` (fixtures only) | `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 /usr/bin/python3 -m pytest -q scripts/tests` |
| [`field/tests/`](field/tests/README.md) | Passive field recorder logic (synthetic fixtures) | `... -m pytest -q scripts/field/tests` |
| [`aerial_demo/tests/`](aerial_demo/tests/README.md) | Demo helpers (image decoding, clustering, A*) | `... -m pytest -q scripts/aerial_demo/tests` |

All three together: 36 passed on 2026-09-25 (`/usr/bin/python3`, run by the docs writer).

---

## Typical pipeline (simulation)

Replace names in `<...>`. `H` and `T` are the interpreters above. Run from the repository root.
The `rae` form does the same with checks; see `docs/USER_GUIDE.md`.

```bash
cd /home/holetown/resource_aware_exploration
H=/home/holetown/hercules_ws/herculesvenv/bin/python
T=.venv-terrain/bin/python

# 0. What is running?                                      (rae status)
$H scripts/sim_status.py

# 1. Launch the simulator standalone on the Cesium map     (rae sim start --ue 52)
#    UE 5.4: add --ue ~/hercules_ws/UE_5.4/Engine/Binaries/Linux/UnrealEditor
#            --project ~/hercules_ws/HERCULES54/Unreal/Environments/Blocks/Blocks.uproject --rpc-timeout 600
mkdir -p experiments/<stamp>_sim_start
$H -u scripts/start_cesium_sim.py --log experiments/<stamp>_sim_start/unreal.log

# 2. Survey: drone up first, then photo + depth from 60 m  (rae survey <name> --point C:0:0)
$H -u scripts/drone_up.py --agl 10
$H -u scripts/survey_topview.py experiments/<date>_<name>_survey --point C:0:0 --alt 60

# 3. Plan: planning grid, route search, route check
$T scripts/plan_routes_from_topview.py experiments/<date>_<name>_survey/C --ground local
python3 scripts/search_routes.py experiments/<date>_<name>_survey/C/plan_grid.npz --prefix R --out experiments/<date>_<name>_survey/C/routes.json
$T scripts/plan_routes_from_topview.py experiments/<date>_<name>_survey/C --ground local --routes experiments/<date>_<name>_survey/C/routes.json

# 4. Capture: a whole session of routes ...
$H -u scripts/run_route_session.py --grid experiments/<date>_<name>_survey/C/plan_grid.npz \
    --routes experiments/<date>_<name>_survey/C/routes_checked.json --order R0 R1 R2 \
    --placement teleport --image-hz 1.0 --throttle-ki 0.3 --session <date>_<name>
#    ... or one straight drive                              (rae husky turn <deg>; rae capture ...)
$H -u scripts/husky_turn.py -- <heading_deg>
$H -u scripts/drive_straight_capture.py --heading-deg <heading_deg> --max-distance 30 --target-speed 0.9 \
    --hover-agl 10 --lead 4 --drone-update-s 2 --drone-vmax 2 --duration 60 --tag <tag>

# 5. Check each capture                                     (rae check <capture>)
$H scripts/check_capture.py experiments/<stamp>_<tag>_capture

# 6. Build a dataset                                        (rae dataset ...)
#    --settings = a copy of ~/Documents/AirSim/settings.json as it was during the captures
python3 scripts/build_route_dataset.py datasets/<name> --settings <settings_snapshot.json> \
    --capture experiments/<stamp>_<tag>_capture:<RUN_ID>:<terrain> [--capture ...]

# 7. Evaluate, then intervals                               (rae eval ...; rae bootstrap <dir>)
python3 scripts/loro_cv.py datasets/<name>/dataset/dataset.json results/<date>_<name>_eval \
    --seeds 0 1 2 --resnet-weights models/pretrained/resnet18_imagenet1k_v1.pth --ridge
python3 scripts/bootstrap_eval.py results/<date>_<name>_eval

# 8. Figures (2026-09-24 rounds only; inputs hard-coded)    (rae figures <dir>)
$T scripts/plot_round_results.py results/<date>_figures

# 9. Refresh the record indexes                             (rae index)
/usr/bin/python3 scripts/index_records.py
```

Notes:
- `python3` above is the terminal's `python3` (**P**, `/home/holetown/ros2_env/bin/python3`), the one the
  2026-09-24 datasets and evaluations used and the one `tools/rae` uses. `.venv-terrain` is for figures
  (step 8) and also runs step 3.
- Step 5 never overwrites an existing `check.json`; a re-check goes to `check_<stamp>.json`
  (`--overwrite` to replace).
- The `session.json` of 2026-09-24 round 2 records `placement teleport`, `image_hz 1.0` and
  `throttle_ki 0.3`; other values in the example are argument defaults or illustrations.
- Settings snapshot: the 2026-09-24 session folders keep a `capture_settings.json`; whether the
  2026-09-24 dataset builds passed exactly that file is unverified. (`import_scripted_capture.py`, when
  run directly without `--capture-settings`, falls back to `<capture>/capture_settings.json`.)
- The 2026-09-24 datasets were built under `results/` by mistake; new datasets go to `datasets/`
  ([knowledge base README](../docs/knowledge_base/README.md)).
- **A pipeline that runs is not a valid result.** Read `acceptance.json`, the label variance and the
  model-minus-constant intervals before calling anything a result (AGENTS.md, research integrity).

## Where outputs go

| Output | Folder |
|---|---|
| Captures, surveys, session logs | `experiments/` |
| Datasets | `datasets/` |
| Evaluations, figures, `RESULTS.md` | `results/` |
| Weights | `models/` |

## Related documents

- [`docs/CODEBASE_MAP.md`](../docs/CODEBASE_MAP.md) — pipeline map and legacy list.
- [`docs/audit/REPO_AUDIT_2026-09-25.md`](../docs/audit/REPO_AUDIT_2026-09-25.md) — per-script purpose, callers, anomalies A1–A24.
- [`docs/knowledge_base/`](../docs/knowledge_base/README.md) — every solved problem; `capture.md` and `simulator.md` for these scripts.
- [`docs/plans/`](../docs/plans/README.md) — plans, including `CESIUM_10RUN_TEST_PLAN.md` (the capture gates).

- `paper_style_figures.py`: `rae paper-figures`; renders existing simulation and real Jackal metrics/images into `results/20261012_paper_style_figures/` (PNG and PDF, provenance recorded). No training.

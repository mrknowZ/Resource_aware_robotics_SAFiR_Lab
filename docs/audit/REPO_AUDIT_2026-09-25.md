# Repository audit — 2026-09-25

**Phase 1 of** `docs/plans/REPO_ORGANIZATION_PLAN_2026-09-25.md` · **Agent:** repo-auditor (read-only) ·
**Commit audited:** `7a892d0` (branch `main`) · **Only file written:** this report.

## 1. Summary

- **Scope covered:** all 72 tracked files in `scripts/` (71 scripts plus `.gitkeep`), all 33 in `ml/`, both ROS 2 packages
  in `ros2_ws/src/`, the 60 tracked files in `simulation/`, plus `setup/`, `config/`, `features/`, `log/`, the
  root files and every top-level folder. There is no `tools/` folder yet; the plan creates it in Phase 2.
- **Current pipeline (verified against source):** 16 scripts, plus 4 current helper tools, plus the `ml/`
  packages (§4a–4d). `docs/CODEBASE_MAP.md` is accurate for these, but **40 of the 71 scripts are not mentioned in it**. That includes two current ones,
  `unreal_launcher.sh` and `ue54_parity_probe.py`, and the plotting scripts.
- **Interpreters are not interchangeable (probed, not assumed):**
  - Only `herculesvenv` has `msgpackrpc`. Every script that imports `hercules_cosysairsim` must use it.
  - `herculesvenv` has no scipy, torch or matplotlib.
  - `plan_routes_from_topview.py` always imports scipy, so it cannot run under `herculesvenv`.
  - DINOv3 needs `transformers`. Only `.venv-terrain` has it, so `loro_cv.py` must run under `.venv-terrain`,
    or its DINOv3 folds fail.
  - System `matplotlib.pyplot` fails to import (NumPy 2.2.6 in `~/.local` against apt matplotlib 3.5.1), so the
    plotting scripts need `.venv-terrain`.
- **Tests pass when each folder is run on its own:**

  | Test folders | Interpreter | Result |
  |---|---|---|
  | `ml/aerial_features/tests`, `scripts/tests`, `ml/terrain_costs`, `ml/data_readiness/tests`, `scripts/aerial_demo/tests`, `scripts/field/tests`, `simulation/.../jackal_j100/tests` | system python3 | 94 passed |
  | dinov2 | `.venv-terrain` | 10 passed |
  | dinov3 | `.venv-terrain` | 8 passed |
  | traversability | `.venv-terrain` | 3 passed |
  | `resource_aware_bringup` | ROS sourced | 73 passed |
  | `terrain_geometry` | `ros2_ws/install` sourced | 19 passed |

  Collecting dinov2 and dinov3 tests together fails, because the test files have the same basenames.
- **Graphify:** `build_knowledge_graph.py --check` reports `CURRENT: 144 source hashes match`.
- **Highest-risk anomalies:**
  1. **A1:** four legacy launchers copy `pilot_leader_follower.json` over the live `~/Documents/AirSim/settings.json`.
     That silently reverts the 2026-09-24 `ScalableClock` fix, so timestamps run 20% slow. One of them is the
     "HERCULES Unreal Engine 5" desktop menu entry.
  2. **A2:** two cleanup scripts kill any Unreal editor, one of them with `pkill -9 -f "UnrealEditor"`.
  3. **A3:** `run_final_capture.sh` publishes `/cmd_vel` at 1 m/s on the default ROS domain.
  4. **A4:** `setup/install_hercules.sh` runs `git add .` and then commits. About 1.13 GB of capture streams under
     `experiments/` are untracked and not ignored, so they would be staged.
  5. **A5:** `setup/build_hercules.sh` rebuilds HERCULES. The KB says a rebuild can drop the GFrameCounter
     kinematics guard.

Legend used below:
- **H** = `/home/holetown/hercules_ws/herculesvenv/bin/python`
- **T** = `.venv-terrain/bin/python`
- **S** = system `python3`
- **S+ROS** = system python3 with `/opt/ros/humble` sourced
- **UE** = Unreal editor Python (`py <file>` in the editor console, or `-ExecCmds`)
- **G** = the Graphify venv
- **any** = standard library, or numpy/PIL only (every interpreter has these)

## 2. Top-level folders and root dot-folders

| Folder | Holds | Tracked? | Size | Notes |
|---|---|---|---|---|
| `.agents/` | 12 `teamwork_preview_*` agent working dirs (BRIEFING, DISPATCH, progress, handoff; 51 files), all from 2026-09-17 18:50–19:26 local time. This is a multi-agent "WP5 costmap + A*" session. Its `ORIGINAL_REQUEST.md` names `experiments/wp5_evaluation` as the output. | ignored (`.gitignore: .agents/`) | 424 KB | Session record; see A10 |
| `.claude/` | `agents/` role files: 5 tracked, 4 new and untracked (docs-writer, repo-auditor, repo-cleaner, toolkit-builder) | `.claude/*` ignored except `agents/` | small | — |
| `.pytest_cache/` | pytest cache | ignored | 60 KB | — |
| `.venv-terrain/` | ML venv with `include-system-site-packages = true`. transformers 5.17 and Pillow 12.3 come from the venv; torch 2.10 from `~/.local`; numpy 1.21.5, scipy 1.8 and matplotlib 3.5.1 from apt. | ignored | 204 MB | See A14 |
| `.vscode/` | `settings.json` | ignored | tiny | — |
| `_QUARANTINE_FABRICATED_DATA_20260917/` | Permanent record of the 2026-09-17 fabrication incident: `fix_corrupted_data.py`, the overwritten capture, the fabricated dataset, models and evals trained on it, plus 20 related failed attempts. Its `README.md` gives the full account. | ignored (deliberately not published) | 656 MB | **Deliberate evidence. Keep as is.** |
| `config/` | `field/j100_0751_recording.json` (used by `scripts/field/record_outdoor.py`); `terrain_awareness/paper_baseline.json` (paper-parameter contract, 1–30 Hz band, not used by the current build); README | tracked (4) | tiny | — |
| `datasets/` | Only `README.md` and `.gitkeep`. The 2026-09-24 datasets were built under `results/`; the KB README documents this. | README tracked; `datasets/*` ignored | ~0 | README describes a `real/`/`synthetic/` layout that has never been used |
| `docs/` | Plans, status, KB, guides, handoffs, archive, diagrams, presentations; `audit/` is new | tracked (115, plus 1 untracked plan) | 19 MB | See §9 for stale references |
| `experiments/` | 98 `*_capture` folders, 12 `*_session` folders, and 22 other folders: dated experiments, the demos `aerial_demo/` and `dinov3_uav_demo/`, `_GENUINE_STUCK_HUSKY_CAPTURES/` (ignored), and the code package `wp5_evaluation/`. During the audit, `INDEX.md` and `README.md` appeared here (untracked, written by the parallel Phase-2 agents). | 876 files tracked (record files, 3 LFS captures, code) | 18 GB | 1.13 GB (1,155 files) is untracked and **not** ignored (A4). 5 capture folders have no record files (A17). |
| `features/` | Only `.gitkeep` (committed 2026-09-03, "Track empty project directories") | tracked (1) | 0 | Nothing reads or writes it (grepped `scripts ml ros2_ws simulation`) |
| `graphify-out/` | Generated code graph (`COMPASS.md`, `GRAPH_REPORT.md`, `graph.compact.txt`, `wiki/`, `graph.html`) | tracked (221) | 7.9 MB | Current. It also indexes code under `experiments/wp5_evaluation` (for example `plan_astar`, `load_dino_costmap`), because `.graphifyignore` excludes only `experiments/20*/` and `experiments/_*/`. |
| `literature/` | Paper PDFs and reading notes | tracked (8) | 13 MB | — |
| `log/` | A **colcon log directory at the repo root** (version-check runs 2026-08-24, test runs 2026-09-21) | 3 tracked (`COLCON_IGNORE`, symlinks `latest`, `latest_version-check`), rest ignored by `log/` | small | A11 |
| `ml/` | Python ML packages (§5) | tracked (33) | small | — |
| `models/` | `pretrained/resnet18_imagenet1k_v1.pth` (46.8 MB, used by `loro_cv.py --resnet-weights`) | **not tracked at all** (`*.pth` ignored), no README | 45 MB | The plan's docs-writer (data) is to add a README |
| `results/` | 33 run folders and files at audit start: evaluations, 2026-09-24 datasets, `20260921_SYNTHESIS.md`, `forest_verification/` (no date prefix) | 839 tracked; `fold_*`, dataset payloads, `*_INVALID_*`, `*_attempt*` ignored | 3.5 GB | — |
| `ros2_ws/` | `src/` with 2 packages (§6); `build/`, `install/`, `log/` are built | src tracked (42) | — | — |
| `rosbags/` | 4 Jackal bags (warehouse r01 and r02, r02 recorder preflight, 2026-09-21 outdoor field trial) | tracked via LFS (7) | 1.4 GB | `20260902T185229Z_j100_warehouse_p1b_r02/` has no `metadata.yaml`, only the `.db3` (A18) |
| `scratch/` | One 32×32 `test.png` (2026-09-16) | **untracked, not ignored** | 8 KB | A9 |
| `scripts/` | 71 scripts (§4) | tracked (72) | small | — |
| `setup/` | 6 install and build scripts (§7) | tracked (6) | small | A4, A5 |
| `simulation/` | HERCULES assets, UE editor scripts, settings templates, simulator patch (§7) | tracked (60); `assets_cc0/` (143 MB) and 3 heightmap PNGs ignored | 163 MB | — |
| `tmp_eval/`, `tmp_fixture/`, `tmp_train/` | Outputs of `run_fixture.py` and a 1-epoch DINOv3 fixture train/eval (2026-09-16). `metrics.json` says `domain: fixture`, `classification: fixture_only`. AGENTS.md names `tmp_fixture/` as the fixture example. | **untracked, not ignored** | 816 KB | A9. `tmp_train/best.pt` is 464 KB. |

## 3. Root files

| File | What it does (from source) | Status | Callers | Suggested action |
|---|---|---|---|---|
| `AGENTS.md`, `README.md` | Project rules; project README | current / **README stale** (§9) | — | README is rewritten in Phase 4 |
| `.gitignore`, `.gitattributes`, `.graphifyignore` | Ignore rules, LFS rules, Graphify exclusions | current | — | repo-cleaner: see A4, A9, A11 |
| `run_capture.sh` | Activates `herculesvenv` and runs `scripts/capture_recorder.py --duration 90` into `experiments/<stamp>_hercules_bounded_capture_pilot`. Its last line says "Please tell Antigravity this folder name". | legacy (2026-09-17 CityMap era; `capture_recorder.py` is superseded) | none | move to a legacy location, or ask user |
| `run_final_capture.sh` | `pkill -9 rviz2`; `pkill -f hercules_ros_bridge.py`; starts `start_rviz.sh` (log to `rviz.log`); **publishes `/cmd_vel` Twist x=1.0, z=0.1 continuously** (log to `cmd_vel.log`); runs `capture_recorder.py` (log to `capture.log`), then kills the publisher | legacy; **hazard** (A3) | none | ask user; do not run |
| `run_fixture.py` | Builds a labelled fixture dataset into `tmp_fixture/` with `ml.aerial_features.fixture` and `pipeline.build` | one-off test helper (fixture only) | none | keep; possibly move with `tmp_*` |
| `run_uav_husky_simulation.sh` | **Symlink with an absolute target**, `/home/holetown/resource_aware_exploration/scripts/run_uav_husky_simulation.sh` | legacy (duplicate entry point) | docs (4) | A12 |
| `start_forest_simulation.sh` | Copies `pilot_leader_follower.json` over `~/Documents/AirSim/settings.json`, then opens the UE 5.2 editor on `/Game/Maps/HerculesForestMap` | legacy (forest environment 2026-09-22); **hazard** (A1) | none | move / ask |
| `start_hercules.sh` | Copies `pilot_leader_follower.json` over the live `settings.json`, runs `colcon build` in `~/hercules_ws/HERCULES/ros2`, then opens the UE 5.2 editor on `/Game/CityMapCalibrated` | legacy; **hazard** (A1). It is the `Exec=` of `~/.local/share/applications/hercules_ue5.desktop` ("HERCULES Unreal Engine 5"). | desktop entry | ask user. Moving it breaks the menu entry. |
| `start_rviz.sh` | Sources ROS, the HERCULES ros2 workspace and `ros2_ws`, then runs `ros2 launch resource_aware_bringup hercules_multi_robot.launch.py launch_rviz:=true husky_api_control:=true` | legacy (ROS-bridge path; the current pipeline is direct RPC) | `run_final_capture.sh` | keep or move |
| `capture.log`, `cmd_vel.log`, `rviz.log` | Output of the 2026-09-17 18:44–19:14 `run_final_capture.sh` run. `capture.log` names `experiments/20260917_185425_hercules_real_capture`; `cmd_vel.log` shows 939 published Twists at x=1.0. | ignored (`*.log`) | — | Evidence from the incident day. Keep, or move beside that capture. |

## 4. Scripts (`scripts/`)

Callers come from `grep` over `scripts ml ros2_ws/src simulation setup config *.sh *.py` and from desktop entries.
A docstring that only mentions a script is not counted as a call and is marked "(mention)".

### 4a. Capture / simulator: current

| Path | Purpose | Status (reason) | Interp. | Main outputs | Callers |
|---|---|---|---|---|---|
| `scripts/unreal_launcher.sh` | Zenity menu to open the UE 5.4 editor or project browser, or UE 5.2. Refuses a project that is already open and warns if RPC is live. | current (new 2026-09-24; KB `tooling.md`) | bash | `~/hercules_ws/launcher_logs/` | `~/.local/share/applications/unreal_launcher.desktop` |
| `scripts/start_cesium_sim.py` | **Starts** UnrealEditor `-game` detached; uses `slomo` so the Husky lands on streamed Cesium ground; recovers the drone. `--ue` and `--project` select 5.2 or 5.4. | current (map step 1) | H | `--log` (required); a running simulator | none in code (provenance string in `run_route_session.py:436`) |
| `scripts/survey_topview.py` | Flies the drone to 60 m over each point and saves nadir photo, depth and metadata | current (map step 2). Does not take off by itself (KB `capture.md:61`). | H | `OUT/<name>/top_scene.png`, `top_depth.npy`, `top_meta.json` | none |
| `scripts/plan_routes_from_topview.py` | Turns a survey into a 0.25 m planning grid: obstacles, clearance, surface-class heuristic. Validates candidate routes. | current (map step 3) | **S or T** (scipy always imported, lines 97 and 129; H lacks it). Which one was used is unverified. | `plan_map.png`, `plan_grid.npz` in the input dir | none |
| `scripts/search_routes.py` | Samples 30k straight lines on `plan_grid.npz` and keeps clear, separated routes | current (map step 3) | any | routes JSON (stdout / `--out`) | none |
| `scripts/run_route_session.py` | Session driver: A* transfer, turn, capture each route, gate check, one retry. Holds the `Rig` class with `ensure_airborne`. | current (map step 4) | H (child hard-coded as `PY=herculesvenv`) | `experiments/<session>_session/` (`session.json`, `session.log`, copied grid and routes) and per-run captures | imported by `ue54_parity_probe.py` |
| `scripts/drive_straight_capture.py` | Drives the Husky straight with closed-loop throttle (no LiDAR); drone glides ahead; auto drone station; spawns `imu_logger.py` | current | H | `experiments/<stamp>_<tag>_capture/` | `run_route_session`, `run_corridor_session`, `capture_landscape_runs`, `ue54_parity_probe` |
| `scripts/imu_logger.py` | Separate-process IMU and pose logger on the sim clock with a shared `--t0-ns`; safe on SIGTERM | current | H (`sys.executable` of parent) | files named by args inside the capture | `drive_straight_capture`, `record_manual_drive_capture`, `autonomous_avoid_capture` |
| `scripts/ue54_parity_probe.py` | Repeats a 5.2 reference run on 5.4 and compares kinematics guard, gates and gyro | current (UE 5.4 port check) | H (imports `run_route_session`). Its docstring says H; `results/20260924_ue54_verification/RESULTS.md` shows `python3`. | `parity.json` next to the new capture | none (results doc) |

### 4b. Data pipeline

| Path | Purpose | Status | Interp. | Main outputs | Callers |
|---|---|---|---|---|---|
| `scripts/build_route_dataset.py` | Preflight and import of each capture, IMU rebuilt from genuine updates (100 Hz), combined build (5 m patch, 1–15 Hz), then `acceptance.json`. Hard-codes the template `results/20260921_dataset_rebuild_corrected/build_config.json`. | current (map step 5) | S or T (runs children with `sys.executable`; needs numpy and PIL). Which was used is unverified. | `OUT/{staging,imports,dataset,logs}/`, `build_config.json`, `acceptance.json` | none |
| `scripts/import_scripted_capture.py` | Adapter that stages a capture for the unmodified `ml.aerial_features.hercules_import`: per-vehicle spawn offset and ground-plane rebase; `--domain synthetic` only | current | S or T | staged dir and import dir (`poses.csv`, `imu.csv`, manifest) | `build_route_dataset`, `check_homography_alignment`, `scripts/tests/test_research_integrity.py` |
| `scripts/make_area_holdout_dataset.py` | Copies a dataset and relabels `run_id`/`site_id` to area ids | current (map step 6) | any | new dataset dir | none |
| `scripts/trim_to_clean_segment.py` | Keeps the longest gap-free IMU segment; originals saved as `.fulltake` | legacy (map: "older IMU clean-up (pre-resampling)") | any | edits the capture in place, with backup | `split_capture_clean_segments` (mention) |
| `scripts/split_capture_clean_segments.py` | Writes one staged view per clean IMU segment (symlinked frames) | legacy (same reason) | any | `out_root/<segment>/` | none |
| `scripts/dedupe_imu.py` | Collapses repeated IMU polls; **rewrites `Husky1/imu.txt` in place** after backing it up to `imu_raw_polled.txt` | legacy (same reason; thread-poller era) | any | edits the capture in place | none |

### 4c. Evaluation and figures

| Path | Purpose | Status | Interp. | Main outputs | Callers |
|---|---|---|---|---|---|
| `scripts/loro_cv.py` | Leave-one-run-out CV over ResNet18, DINOv2 and DINOv3 (`sys.executable -m ml...`), with `--ridge`, a frozen protocol and complete-coverage checks | current (map step 6) | **T** (DINOv3 needs `transformers`; S lacks it, probed) | `results/<name>/fold_*`, `loro_summary.json`, `protocol.json` | `bootstrap_eval`, `make_area_holdout_dataset`, `colour_ridge_baseline` (mentions); tests import it |
| `scripts/colour_ridge_baseline.py` | Ridge regression on 7 colour statistics, the floor a deep model must beat | current | any | `output` JSON (per fold) | `loro_cv.py:158` |
| `scripts/bootstrap_eval.py` | Cluster bootstrap by run: model minus constant RMSE/MAE with 95% CI | current | any | `bootstrap_summary.json`, `BOOTSTRAP.md` in the eval dir | none (read by `plot_round_results`) |
| `scripts/plot_round_results.py` | Three figures for the 2026-09-24 Cesium rounds; input paths hard-coded to `results/20260924_*` | current (for those results) | **T** (system pyplot import fails, verified) | 3 PNGs in the given dir (`results/20260924_figures`) | none |
| `scripts/plot_wp5_comparison.py` | Figures for the 2026-09-20 WP5 three-way comparison | one-off (historical, CityMap-era results) | T | `results/20260920_wp5_three_way_comparison/figures/` | none |
| `scripts/plot_wp5_expanded.py` | Figures for the 2026-09-21 expanded WP5 (167 samples, 3 seeds) | one-off (historical) | T | `results/20260921_wp5_expanded_dataset/figures/` | none |

### 4d. Diagnostics and verification tools

| Path | Purpose | Status | Interp. | Main outputs | Callers |
|---|---|---|---|---|---|
| `scripts/check_homography_alignment.py` | Uses the Husky as a fiducial to check the patch homography. **Moves the drone** (`moveToPositionAsync`, `--goto-lead`). | current verification tool (map) | H (airsim plus `ml` import) | `results/20260921_homography_alignment_check/` (default `--out`) | none |
| `scripts/overlay_labels_on_frames.py` | Draws Mz on aerial frames for human inspection | current verification tool (map) | any | `outdir/*.png` | none |
| `scripts/build_knowledge_graph.py` | Offline Graphify build; `--check` verifies freshness | current | G | `graphify-out/` | AGENTS.md, agents |
| `scripts/ask_local.py` | Queries the local Ollama (`127.0.0.1:11434`) about files or logs | current helper | any (stdlib) | stdout | none |
| `scripts/drive_coach.py` | Read-only live feedback on whether human driving yields valid samples | dormant (manual-drive era 2026-09-20; not in map) | H | stdout | none |
| `scripts/resource_dashboard.py` | Local web dashboard on `:8760`; polls RPC at 20 Hz by default (its docstring warns of IMU contention) | dormant (2026-09-21; not in map; same polling risk as `telemetry_dashboard`) | H | HTTP page | none |
| `scripts/check_states.py` | Prints both vehicles' poses and collision state (read-only; no `main`, no argparse) | one-off | H (`import setup_path`, which exists in PythonClient) | stdout | none |
| `scripts/test_husky_physics.py` | Issue-1 physics test. **Drives the Husky** (`setCarControls`) for 30 s. | one-off (2026-09-18 era) | H (shebang) | **`docs/status/logs/`** (A16) | none |
| `scripts/run_cesium_cold_test.py` | Cesium camera-registration experiment; teleports the drone; runs `py /tmp/cesium_deregister.py` | one-off; **broken dependency**: `/tmp/cesium_deregister.py` does not exist | H | **`docs/status/logs/*.png`** (A16) | none |

### 4e. Field (Jackal) and ROS

| Path | Purpose | Status | Interp. | Main outputs | Callers |
|---|---|---|---|---|---|
| `scripts/field/record_outdoor.py` | Passive ROS 2 recorder (`describe`, `preflight`, `record`, `audit`); never commands motion | current for field work (dormant; field evaluation needs separate approval) | S+ROS | `rosbags/<stamp>_<scenario>/` and a JSON report | `record_jackal_outdoor.sh` |
| `scripts/record_jackal_outdoor.sh` | Wrapper: `record_outdoor.py record --scenario --output-base` | current (field) | bash, then S | same | none |
| `scripts/field/collect_stationary_diagnostics.sh` | Read-only `ros2` CLI snapshots with an 8 s timeout each into a new directory | current (field) | bash + ROS | `NEW_OUTPUT_DIRECTORY/*.txt` | none |
| `scripts/sync_to_jackal.sh` | `rsync -avz` of the whole repo to `administrator@192.168.131.1` | dormant; excludes are stale (A15) | bash | remote copy | none |
| `scripts/hercules_teleop.py` | ROS keyboard teleop: publishes `/cmd_vel` and `/drone/cmd_vel` and calls `/drone/takeoff` | legacy (ROS-bridge path, 2026-09-11) | S+ROS | ROS topics | `run_uav_husky_simulation.sh teleop` |
| `scripts/run_uav_husky_simulation.sh` | Modes `all`, `unreal`, `ros`, `teleop`, `clean`, `restart`. `unreal` **overwrites the live `settings.json`**; `clean` and `restart` run `pkill -9 -f "UnrealEditor"` and `"ros2 launch"`. | legacy; **hazard** (A1, A2) | bash | — | root symlink; docs |
| `scripts/clean_all_hercules.sh` | TERM, then KILL, of processes matched by `pgrep -f` patterns, including `UnrealEditor.*Blocks\.uproject` (matches **both** the 5.2 and 5.4 projects) | legacy; **hazard** (A2) | bash | — | none |
| `scripts/clean_start_hercules.sh` | Copies repo settings over the live `settings.json`, **then** backs up the already-overwritten file. Tells the user to run `scripts/create_player_start.py` and `scripts/monitor_spawn_agent.py`; both paths are wrong (the files are in `scripts/hercules_diagnostics/`). | legacy; **broken** (A1, A13) | bash | — | none |

### 4f. Legacy capture and spawn tools (superseded; do not use for new captures)

| Path | Purpose | Status (reason) | Interp. | Callers |
|---|---|---|---|---|
| `scripts/hold_until_cesium_ground.py` | Pauses physics until Cesium ground exists | legacy (map: pausing stops Cesium streaming) | H | none |
| `scripts/pin_until_ground.py` | Re-applies the pose at 5 Hz until ground exists | legacy (map) | H | none |
| `scripts/drone_follow.py` | Per-tick velocity follower | legacy (map: orbits at 35–45° tilt) | H | `check_homography_alignment` (mention) |
| `scripts/autonomous_avoid_capture.py` | LiDAR-avoiding drive plus nadir capture | legacy (map: LiDAR segfaults on foliage). Named in `.gitignore`/`.gitattributes` comments as the reproduction path for the 3 LFS captures. | H | imports `reactive_nav`, spawns `imu_logger` |
| `scripts/hercules_obstacle_avoid_drive.py` | LiDAR forward-corridor avoider | legacy (map) | H | mentions only |
| `scripts/reactive_nav.py` | VFH-style sector steering (pure numpy, imported as a library) | legacy (map) | any | `autonomous_avoid_capture` |
| `scripts/run_corridor_session.py` | Back-and-forth runs on one known-clear corridor | legacy (map: superseded by `run_route_session`) | H | none |
| `scripts/capture_landscape_runs.py` | Traverse set on the validation landscape | legacy (map) | H | none |
| `scripts/telemetry_dashboard.py` | Web telemetry board. "Refresh Map" teleports the drone and overwrites the tracked `simulation/hercules/forest/hercules_forest_orthomap_full.png`. | legacy (map; KB `tooling.md:11`) | H | none |
| `scripts/record_human_drive.py` | Human-drive recorder, IMU in a thread | legacy (map; the GIL starves the thread) | H | none |
| `scripts/record_manual_drive_capture.py` | Human-drive recorder, IMU in a subprocess | legacy for routes (map: "fine for human driving") | H | none |
| `scripts/capture_recorder.py` | Original 2026-09-17 recorder: hard-codes `moveToZAsync(-10)` and teleports the Husky | **legacy, not in map** (`autonomous_avoid_capture.py` docstring §1 describes its altitude defect) | H | root `run_capture.sh`, `run_final_capture.sh` |
| `scripts/spawn_guard.py` | 1,724-line CityMap underground-spawn guard with `--dry-run` and `--self-test` | **legacy, not in map** (CityMap era; replaced by `start_cesium_sim.py`; only cited in 2026-09-20/21 handoffs) | H (its docstring says `python3`, which works only with H activated) | none |
| `scripts/hercules_preflight_clear_spawn.py` | Nudges vehicles out of Cesium tile collision | **legacy, not in map** (2026-09-17) | H | `spawn_guard` (mention) |
| `scripts/setup_forest_environment.py` | Checks whether the Fab "Chestnuts_Pack" is installed | **one-off/legacy, not in map** (forest env 2026-09-22; `ask_local.py` docstring calls the forest "a flat collision plane") | any | `docs/guides/HERCULES_FOREST_SETUP.md` |
| `scripts/build_forest_map.sh` | Headless UE 5.2 run of `simulation/hercules/forest/build_forest_map.py` to generate `HerculesForestMap.umap` | **one-off/legacy, not in map** | bash (runs UE) | none |

### 4g. Unreal-editor diagnostics (`scripts/hercules_diagnostics/`, 9 files, all committed in `b632193` on 2026-09-20)

All nine are UE editor Python (`import unreal`), from the CityMap PlayerStart/spawn investigation. Status: **one-off /
legacy**. None has callers apart from `clean_start_hercules.sh`, which points at the wrong paths.

| File | Read-only? |
|---|---|
| `inspect_map.py`, `inspect_hits.py`, `check_both_maps.py`, `test_trace.py` | read-only (line traces, actor listing; `check_both_maps` loads two maps) |
| `add_player_start.py` | **destroys and spawns PlayerStart actors** (does not save) |
| `create_player_start.py` | **destroys and spawns a PlayerStart, saves the level, writes `~/Documents/AirSim/settings.json`** |
| `diagnose_and_set_spawn.py`, `step_by_step_solve.py` | **write `~/Documents/AirSim/settings.json`** |
| `monitor_spawn_agent.py` | writes `log/hercules_spawn_monitor.json` (the file does not exist now) |

### 4h. Demos and tests

| Path | Purpose | Status | Interp. | Outputs / notes |
|---|---|---|---|---|
| `scripts/aerial_demo/capture_rgb.py` | Grabs one ROS frame from `/drone/camera/downward/image_raw` | one-off demo | S+ROS | `experiments/aerial_demo/input/` |
| `scripts/aerial_demo/represent.py` | Frozen CPU DINOv2 tokens, then PCA and k-means, plus explicitly synthetic costs and A* | one-off demo. **But** `ml/dinov2/features.py` relies on the cache it populated (`~/.cache/aerial_demo/dinov2`, `dinov2_vits14_pretrain.pth`; both exist). | T | `experiments/aerial_demo/` |
| `scripts/aerial_demo/run_demo.sh` | Runs the two above | one-off | bash | — |
| `scripts/dinov3_demo/extract_features.py`, `run_pipeline.sh` | Frozen DINOv3 tokens and PCA on one UAV image | one-off demo | T | `experiments/dinov3_uav_demo/results` (refuses to overwrite) |
| `scripts/tests/test_research_integrity.py` | Fixture-only tests of `loro_cv` and `import_scripted_capture` integrity guards | test (passes) | S | — |
| `scripts/field/tests/test_record_outdoor.py` | Fixture tests of the passive recorder | test (passes) | S (+ROS msgs) | — |
| `scripts/aerial_demo/tests/test_demo.py` | Demo helper tests | test (passes) | S | — |

## 5. `ml/` packages

All modules are run from the repo root (`python -m ml.<pkg>.<mod>`). No `setup.py`; `ml/` itself has no `__init__.py`.

| Package / file | Purpose | Status | Interp. | Used by | Tests |
|---|---|---|---|---|---|
| `ml/aerial_features/pipeline.py` | Offline planar patch generation and labels (`build`, `interpolate_pose`, `time_series`) | current | S or T | `build_route_dataset` (`-m`), `hercules_import`, regressors, `loro_cv` | `tests/test_pipeline.py` pass |
| `ml/aerial_features/hercules_import.py` | Converts a HERCULES capture into poses, IMU, manifest and homographies | current | S or T | `import_scripted_capture`, `check_homography_alignment` | `tests/test_hercules_import.py` pass |
| `ml/aerial_features/fixture.py`, `hercules_fixture.py` | Labelled synthetic fixtures (test only) | test support | any | tests, `run_fixture.py` | — |
| `ml/aerial_features/hercules_generate_dataset_pilot.yaml` | "Preparation only — NOT run", config for the upstream HERCULES `generate_dataset.py` | unused | — | none | — (stale doc paths, §9) |
| `ml/data_readiness/audit.py` | Read-only SQLite rosbag inventory. Also supplies `sha256`, imported by the pipeline and all trainers. | current (as a dependency) | S (rclpy imported lazily) | pipeline, trainers | pass |
| `ml/terrain_costs/labels.py` (+`__init__`) | Mz and Momega, Welch PSD, band power | current | any | pipeline | `test_labels.py` pass (stand-alone `sys.path` hack) |
| `ml/traversability/baseline.py` | ResNet18 plus constant baseline, train and evaluate CLI | current | T | `loro_cv` (`resnet18`), dinov2/3 regressors | pass (T) |
| `ml/dinov2/features.py`, `regressor.py` | Frozen DINOv2 ViT-S/14 from a local hub clone and checkpoint | current | T | `loro_cv` (`dinov2`) | 10 pass (T) |
| `ml/dinov3/features.py`, `regressor.py` | Frozen DINOv3 ViT-S/16 via HF `transformers` | current | **T only** | `loro_cv` (`dinov3`) | 8 pass (T) |
| `ml/requirements-terrain.txt` | numpy 1.21.5, Pillow 9.0.1, torch 2.10.0, torchvision 0.25.0, pytest 6.2.5 | stale vs. venv (A14) | — | — | — |
| `ml/README.md` (5 lines), `ml/dinov3/README.md` (3 lines) | Minimal | — | — | — | — |

## 6. ROS 2 packages (`ros2_ws/src/`)

| Package | Type | Contents | Status | Tests |
|---|---|---|---|---|
| `resource_aware_bringup` | ament_cmake | (a) **HERCULES ROS bridge**: `hercules_ros_bridge.py` (odometry, TF, cameras, LiDAR, OctoMap input; `/cmd_vel` to the Husky, `/drone/cmd_vel` to the drone), `hercules_camera_bridge.py`, `hercules_twist_to_car_cmd.py`, `hercules_uav_controller.py`, `hercules_multi_robot.launch.py` plus rviz and urdf. (b) **J100 Phase-1 Nav2**: `j100_first_motion_watchdog.py`, `j100_nav2*.launch.py`, `j100_first_motion_*.launch.py`, `j100_phase1_rviz.launch.py`, Nav2 and controller YAMLs, BT XMLs, C++ `j100_map_freshness_probe`. | (a) not used by the current pipeline, which is direct RPC with no ROS; called only by the legacy `start_rviz.sh` and `run_uav_husky_simulation.sh`. Whether anyone still uses it is unverified. (b) frozen Gazebo/Phase-1 evidence (AGENTS.md D-012). | 73 pass (S+ROS) |
| `terrain_geometry` | ament_python | Passive PointCloud2 to elevation, slope and obstacle layers; console scripts `terrain_mapper`, `hercules_lidar_readonly`; `terrain.launch.py` | dormant (not in current pipeline) | 19 pass with `ros2_ws/install` sourced; collection errors without it |

## 7. `simulation/`, `setup/`, `config/`, `features/`, `log/`

| Path | What | Status / note |
|---|---|---|
| `simulation/hercules/patches/0001-hercules-local-simulator-fixes.patch` + README | Local HERCULES C++ fixes, including the GFrameCounter kinematics guard (KB `simulator.md`) | **critical; keep** |
| `simulation/hercules/uav_husky/config/pilot_leader_follower.json` | AirSim settings template, `"ClockType": "SteppableClock"`, PIP subwindows visible | **stale vs. the live `~/Documents/AirSim/settings.json`** (A1). The live file has `ScalableClock` and hidden subwindows, and is not tracked anywhere. |
| `simulation/hercules/uav_husky/config/*.bak`, `rough_terrain_visual_demo.json`, `uav_husky_stationary.json`, `tools/unreal_create_rough_demo.py` | Older templates and a tracked backup | legacy; keep |
| `simulation/hercules/cesium/*.py` (8) | UE-editor CityMap georeference calibration and collision tuning; `coexistence_probe.py` is H | legacy (2026-09-17 to 09-19); cited in handoffs |
| `simulation/hercules/validation_env/*` | Landscape heightmap baker (any), UE level prep, `keep_one_tileset.py` (Cesium 10-run plan Phase 0), `cesium_only_level.py` (KB) | mixed; `make_landscape_heightmap.py` regenerates the ignored PNGs |
| `simulation/hercules/forest/*` | Forest builder (UE), orthomaps (used by `telemetry_dashboard`), `test_mat.py` (no callers), crops | legacy (forest env) |
| `simulation/hercules/jackal_j100/*` | J100 glTF generator and validator, UE import tools, plugin assets (`.uasset`, `.umap`) | dormant; tests pass |
| `setup/build_hercules.sh` | Extracts UE 5.2 and runs HERCULES `setup.sh` and `build.sh` | **hazard** (A5) |
| `setup/build_fix_conda.sh` | Builds `HERCULES/ros2` with conda stripped from PATH | historical |
| `setup/install_hercules.sh` | **`git add .` + commit + tag `gazebo_freeze_v1`**, then `sudo apt-get install`, then clones HERCULES | historical; **hazard** (A4). The tag already exists. |
| `setup/install_cesium.sh` | Downloads Cesium for Unreal v2.11.1 (UE 5.2) | historical |
| `setup/install_gemini_cli.sh` | `sudo apt-get remove libnode-dev`, installs Node 20 and `@google/gemini-cli` globally | unrelated to the research; ask user |
| `setup/check_deps.sh` | Read-only vulkaninfo, df, dpkg and nvidia-smi | keep |
| `config/*` | See §2 | `paper_baseline.json` is not used by the current build |
| `features/` | `.gitkeep` only | A8 |
| `log/` | Stray colcon log dir | A11 |

## 8. Anomalies

| # | Path | What is odd | Evidence | Suggested action |
|---|---|---|---|---|
| A1 | `start_hercules.sh`, `start_forest_simulation.sh`, `scripts/run_uav_husky_simulation.sh` (`unreal` and `all` modes), `scripts/clean_start_hercules.sh` | Each copies `simulation/hercules/uav_husky/config/pilot_leader_follower.json` over the live `~/Documents/AirSim/settings.json`. That reverts the 2026-09-24 fixes (SteppableClock runs 0.80× real time; PIP subwindows cap the IMU rate). The fixed live settings file is not in the repo. | `diff` of live vs. repo: `ClockType` ScalableClock vs. SteppableClock; `Visible` false vs. true. KB `simulator.md:9-12`. `hercules_ue5.desktop` `Exec=` points to `start_hercules.sh`. | **Ask user.** Do not run these; the menu entry is live. Consider tracking the current settings as the template. |
| A2 | `scripts/run_uav_husky_simulation.sh clean/restart`; `scripts/clean_all_hercules.sh` | `pkill -9 -f "UnrealEditor"` (any editor, SIGKILL, unsaved work lost) and `pkill -9 -f "ros2 launch"`. `clean_all_hercules.sh` matches `UnrealEditor.*Blocks\.uproject`, which is **both** the 5.2 and 5.4 projects. | Source lines quoted in §4e | Ask user; mark as dangerous in READMEs; `tools/rae` must not wrap them |
| A3 | `run_final_capture.sh` | Publishes `geometry_msgs/Twist` x=1.0 on `/cmd_vel` in the default ROS domain until the capture ends; also `pkill -9 rviz2`. It cannot know whether a physical robot is listening. | Script source; `cmd_vel.log` (939 messages) | Ask user; move to legacy; never run with a robot on the network |
| A4 | `setup/install_hercules.sh`; `.gitignore` | Runs `git add .` then `git commit`. The current ignore rules leave 1,155 capture files (1.13 GB) under `experiments/*_capture/{Drone1,Husky1}/`, plus `scratch/` and `tmp_*`, untracked **and not ignored**, so they would be staged. | `git ls-files --others --exclude-standard experiments`, sizes summed | repo-cleaner: add ignore rules for raw capture streams (keep record files). Ask user before running the setup script. |
| A5 | `setup/build_hercules.sh` | Runs HERCULES `build.sh`. A rebuild "can silently delete the GFrameCounter kinematics guard". | `drive_straight_capture.py` docstring lines 9–11; patch in `simulation/hercules/patches/` | Keep; README warning: reapply or verify the patch after any build |
| A6 | `docs/CODEBASE_MAP.md` | 40 of 71 scripts are not listed, including current `unreal_launcher.sh`, `ue54_parity_probe.py` and `plot_round_results.py`, and legacy `capture_recorder.py`, `spawn_guard.py` and `hercules_preflight_clear_spawn.py`. No interpreter column. | loop over `git ls-files scripts` against grep of the map | docs-writer: add a column and a legacy list (Phase 4) |
| A7 | Interpreter requirements | Undocumented and easy to get wrong: see §1. KB `tooling.md:14` covers only matplotlib. | Import probes of H, T and S | Record per script in READMEs; `tools/rae` should pick the interpreter |
| A8 | `features/` | Empty placeholder (`.gitkeep`); nothing reads or writes it | grep; commit `db85aec` | keep or ask user |
| A9 | `scratch/`, `tmp_eval/`, `tmp_fixture/`, `tmp_train/` | Untracked and not ignored, since 2026-09-16. Flagged as undecided in handoffs 09-20 and 09-21. `tmp_*` are honest fixture outputs (`domain: fixture`) that AGENTS.md cites as the convention example. | `git status`; `tmp_eval/metrics.json`; quarantine README "What is NOT quarantined" | Ignore (repo-cleaner). Do not delete, because AGENTS.md and the quarantine README reference `tmp_fixture/`. Ask user about `scratch/test.png`. |
| A10 | `.agents/` | Agent-session record (12 roles, 51 files) of the 2026-09-17 WP5 costmap/A* work that produced `experiments/wp5_evaluation/` (tracked code). Same date as the fabrication incident; the files contain integrity-guard notes, not fabricated data (grepped). | `ORIGINAL_REQUEST.md`; timestamps | Keep (already ignored); ask user whether to archive it next to `experiments/wp5_evaluation/` |
| A11 | `log/` | colcon log dir at the repo root (colcon was run from the root, not `ros2_ws/`). `latest` and `latest_version-check` are tracked symlinks to ignored directories, so they dangle in a clone. `.gitignore` has `log/`, but the 3 files were committed in `c2e837e` (2026-08-26). `monitor_spawn_agent.py` also writes here. | `git ls-files log`; `readlink` | Ask user: untrack via `git rm --cached` (keep on disk), or leave |
| A12 | `run_uav_husky_simulation.sh` (root) | Tracked symlink with an **absolute** target; a second entry point to a legacy script | `ls -la` | Keep or move with the legacy launchers; ask user |
| A13 | `scripts/clean_start_hercules.sh` | (a) Takes the "backup" **after** overwriting `settings.json`, so the backup is the repo template, not the user's file. (b) Tells the user to run `scripts/create_player_start.py` and `scripts/monitor_spawn_agent.py`; both moved to `scripts/hercules_diagnostics/`. | Source lines 8–13 and 22–23 | Mark broken or legacy; ask user |
| A14 | `ml/requirements-terrain.txt` vs. `.venv-terrain` | Not reproducible from the file: `transformers` (required by DINOv3) is missing; the venv has Pillow 12.3.0, not 9.0.1. The venv mixes apt numpy/scipy/matplotlib, `~/.local` torch and venv-local transformers (`include-system-site-packages = true`). | `pyvenv.cfg`; `module.__file__` probes | Record the real versions (AGENTS.md rule 9); ask user before changing the venv |
| A15 | `scripts/sync_to_jackal.sh` | Excludes only `.git/lfs`, ros2 build dirs, `rosbags/` and caches. It would rsync `experiments/` (18 GB), `results/` (3.5 GB), `_QUARANTINE_FABRICATED_DATA_20260917/` (656 MB), `.venv-terrain/`, `models/` and `.git/` to the robot. | Source lines 32–42 | Ask user; update the excludes before any field use |
| A16 | `scripts/test_husky_physics.py`, `scripts/run_cesium_cold_test.py` | Write outputs into `docs/status/logs/` (8 tracked files, 5.1 MB) instead of `experiments/` or `results/`. `run_cesium_cold_test.py` depends on `/tmp/cesium_deregister.py`, which does not exist. | Hard-coded paths; `ls /tmp` | Keep as one-off; note in the README |
| A17 | 5 capture folders: `20260923_190044_..._landscape_test_00_east_xm15_capture` (47 MB, 60 drone files, no metadata), `20260924_001302_..._cesium10b_01_R11_a2_capture`, `20260924_014009_..._round2_05_NO1_a1_capture`, `20260924_020726_..._round2c_01_SE1_a1_capture`, `20260924_154018_ue54_parity_INVALID_logger_abort_capture` (each 16 KB of empty `Drone1/` and `Husky1/`) | Aborted runs with no record files, so Phase 0 had nothing to commit. The last is documented in `results/20260924_ue54_verification/RESULTS.md:54`. The R11/NO1/SE1 names appear in the `cesium10g`, `round2b` and `round2e` `session.json` files. | `ls`, `du` | Keep (evidence of aborts); index them as aborted |
| A18 | `rosbags/20260902T185229Z_j100_warehouse_p1b_r02/` | `.db3` only, no `metadata.yaml`, so `ros2 bag` cannot open it directly. The sibling `_recorder_option_preflight` folder has one. | `ls` | Ask user; do not fabricate metadata. `ros2 bag reindex` could regenerate it if the user wants. |
| A19 | `experiments/wp5_evaluation/`, `experiments/aerial_demo/spawn_fix/prepare_spawn.py`, `experiments/2026083*/…/*.py` | Code under `experiments/`; `wp5_evaluation` is a package with tests that Graphify indexes (god nodes `plan_astar`, `load_dino_costmap`). `wp5_evaluation/tests/test_adversarial_stress.py` references a non-existent `_QUARANTINE…/pose.csv` (deliberate rejection test). | `git ls-files experiments \| grep .py` | Keep in place (evidence); describe in `experiments/README.md` |
| A20 | ML test layout | `ml/dinov2/tests` and `ml/dinov3/tests` have the same test basenames and no `__init__.py`, so collecting them together fails. The plan's Phase 3 command covers only `ml/aerial_features/tests scripts/tests`. | pytest collection error, verified | Code-reviewer: run each folder separately; ask user before adding `__init__.py` |
| A21 | `docs/README.md`, root `README.md`, `docs/reference/REPOSITORY_MAP.md`, `docs/reference/CODEBASE_KNOWLEDGE.md` | Four overlapping "start here" or map documents, all older than `CODEBASE_MAP.md`. They say DINOv2/DINOv3 are "Planned" or "remains planned", and do not mention `knowledge_base/` or `CODEBASE_MAP.md`. | §9 | Phase 4 rewrite; mark the old maps historical |
| A22 | `_QUARANTINE_FABRICATED_DATA_20260917/` | Not an anomaly: the deliberate permanent record of the 2026-09-17 fabrication (656 MB, ignored, README inside). Listed only so nobody treats it as clutter. | its `README.md` | **Keep; never move or delete** |
| A23 | `simulation/hercules/uav_husky/config/pilot_leader_follower.json.camera3-original-20260915T080256Z.bak` | Tracked `.bak` file | `git ls-files` | keep (history); ignore |
| A24 | `.gitkeep` in non-empty `scripts/`, `ml/`, `simulation/` | Leftover placeholders | `ls` | ignore |

## 9. Stale documentation references

These are path references that do not exist, found by scanning every tracked `.md` file outside `experiments/`, `results/` and
`graphify-out/`. False positives were removed: upstream-HERCULES `docs/*.md` paths quoted in
`guides/hercules_investigation_part*.md` and `plans/CESIUM_SETUP_PLAN.md`, prose such as "simulation/offline",
package-relative paths, and deliverables of this plan that did not exist when the audit started (`tools/rae`,
`docs/USER_GUIDE.md`, `experiments/INDEX.md`, `results/INDEX.md`, `scripts/index_records.py`,
`docs/audit/CLEANUP_REPORT_2026-09-25.md`). Some of these appeared while the audit ran, because Phase-2 agents work in
parallel. The code-reviewer should re-check them in Phase 3.

**Live documents:**

| Where | Reference | Reality |
|---|---|---|
| `docs/reference/CODEBASE_KNOWLEDGE.md:33` | `scripts/j100_first_motion_watchdog.py` | It is at `ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py` |
| `docs/reference/REPOSITORY_MAP.md:14` | `ml/energy/`, `ml/energy_model/`, `ml/jafar/` ("Legacy reserved directories") | Do not exist |
| `docs/reference/REPOSITORY_MAP.md` | `ml/dinov2/`, `ml/dinov3/` listed as "Planned" | Implemented, with tests |
| `docs/guides/DATA_MANAGEMENT.md:104` | `ml/energy/` | Does not exist |
| `README.md` (root) | "`ml/dinov2/` remains planned"; Graphify link to `docs/reference/CODEBASE_KNOWLEDGE.md` (2026-09-09) | Stale; the map is `docs/CODEBASE_MAP.md` |
| `docs/README.md` | Index omits `knowledge_base/`, `agents/`, `audit/`, `outreach/`, `presentations/`, `CODEBASE_MAP.md`; "Start at `status/ISSUE_RESOLUTION_20260921.md`" | AGENTS.md now says start at `CODEBASE_MAP.md` |
| `ml/aerial_features/hercules_generate_dataset_pilot.yaml` (header) | `docs/HERCULES_PILOT_PLAN.md`, `docs/AI_HANDOFF_STAGE_REPORT.md` | Moved to `docs/archive/.../HERCULES_PILOT_PLAN.md` or `docs/plans/HERCULES_PILOT_PLAN.md`, and `docs/handoffs/AI_HANDOFF_STAGE_REPORT.md` |
| `scripts/clean_start_hercules.sh:22-23` | `scripts/create_player_start.py`, `scripts/monitor_spawn_agent.py` | They are in `scripts/hercules_diagnostics/` |
| `docs/knowledge_base/simulator.md:12` | backup `settings.json.bak_20260924` (in `~/Documents/AirSim/`) | Not present. The backups there are `settings.backup.20260924T001329Z.json`, `settings.json.bak.1789012100` and `settings.json.camera3-original-20260915T080256Z.bak`. |
| User memory `MEMORY.md` (outside repo) | `docs/CESIUM_SETUP_PLAN.md` | It is at `docs/plans/CESIUM_SETUP_PLAN.md` |

**Historical documents** (handoffs and archive; expected to be stale, listed for completeness, do not edit):
- `docs/handoffs/AI_HANDOFF_STAGE_REPORT.md:44`: `docs/JACKAL_OUTDOOR_SENSOR_TRIAL_PLAN.md` is missing everywhere.
- `docs/handoffs/AI_HANDOFF_2026-09-18_FULL_CONTEXT.md`: `rosbags/results`.
- `docs/archive/pre_dino_alignment_20260914/*`: about 46 references, mostly pre-2026-09-16 flat `docs/*.md` paths and never-created
  `scripts/data/*`, `simulation/clearpath`, `config/husky`, `config/jackal`.
- `docs/diagrams/archive/pre_paper_dinov3/CODEBASE_VISUALIZATION.md`: 13 references of the same kind.

## 10. Not verified (stated honestly)

- Which interpreter actually ran `build_route_dataset.py`, `plan_routes_from_topview.py` and `loro_cv.py` for the
  2026-09-24 results. It is not recorded in `protocol.json` or the logs. The requirements above come from import probes.
- Whether anyone still uses the ROS-bridge path (`hercules_multi_robot.launch.py`) or `terrain_geometry`.
- Whether `/cmd_vel` from `run_final_capture.sh` or `hercules_teleop.py` would reach a physical Jackal on the field
  network. The J100 config uses the `/j100_0751` namespace, but this was not tested and must not be.
- Runtime behaviour of any simulator script. None was run, and no RPC connection was made, per this audit's safety rules.

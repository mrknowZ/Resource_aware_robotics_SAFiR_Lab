# Tooling pitfalls (these recurred — check before running)

### Folder structure correction (2026-10-13)

- **What happened:** a structure review added several new guides, although the
  requested improvement was to organize the existing tree.
- **Why:** documentation was used in place of a focused file move.
- **How found:** the user corrected the scope. The fixture runner was the only
  safe root command to relocate without changing cited capture or model paths.
- **Fix:** keep the runner in the existing `scripts/tests/` folder and document
  its use in that folder's README. Remove the new guides and record this lesson
  here. Existing data, results and historical paths stay where they are.
- **Evidence:** `python3 -m scripts.tests.run_fixture` in a temporary directory
  produced `domain: fixture`; Graphify freshness and commit record in handoff.

| Pitfall | Correct form |
|---|---|
| `pgrep -f` / `pkill -f "pattern"` matches **your own shell** and kills it (exit 144) — happened again 2026-09-24 | `ps -eo pid,comm \| awk '$2=="UnrealEditor"'`, then `kill <PID>` |
| `ps -eo … -p PID` — `-e` overrides `-p` | `ps -o … -p PID` |
| Stopping a real Jackal field recording from an agent shell: `pkill -f` would match the agent's own shell, and Ctrl+C cannot reach a background job (added 2026-09-26) | `kill -TERM $(pgrep -f '^python3 .*record_outdoor\.py record')`: the `^python3` anchor skips the bash line; `record_outdoor.py` turns SIGTERM into its Ctrl+C path (finishes the bag, runs the audit). Match and stop tested on a dummy process 2026-09-26, not yet on the robot. Plan: `docs/plans/JACKAL_OUTDOOR_SESSION1_PLAN_2026-09-26.md` |
| Counting processes with `grep` counts the grep/bash line itself | filter `!/awk/ && !/bash -c/` |
| `nohup setsid … &` reports "Done" at once; the launcher PID is not the python PID | find the python PID explicitly |
| Piped child output is block-buffered | `python -u` |
| `pytest` crashes on ROS plugins | `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -m pytest …` |
| Dashboard "Refresh Map" teleports the drone to 150 m and overwrites `simulation/hercules/forest/hercules_forest_orthomap_full.png` | don't press it during captures; restore with `git checkout -- <file>` |
| Telemetry dashboard polls in a tight loop (one UE thread at 100%) | don't run it during captures |
| A long `sleep` in a Bash call is blocked | background command with an `until` loop, or Monitor |
| `matplotlib` crashes on import under the terminal's default `python3` (`~/ros2_env`, NumPy 2.2.6; the system matplotlib was compiled against NumPy 1.x). `/usr/bin/python3` (NumPy 1.21.5) imports it fine (checked 2026-09-25) | plot with the project venv: `.venv-terrain/bin/python scripts/plot_round_results.py results/<dir>` |
| `git switch`/`checkout` in the simulator checkout (then `~/hercules_ws/HERCULES`, now `~/hercules_ws/HERCULES54`) silently **overwrites git-ignored files** (e.g. `Blocks.uproject`) — broke the 5.2 project on 2026-09-24 | never switch branches in the simulator's checkout; use `git worktree add` for other branches |
| Shared y-axes in matplotlib: calling `invert_yaxis()` on every subplot flips the shared axis back and forth; blanking tick labels on one blanks them on all | don't share y for categorical rows; set `ylim` explicitly per panel |

### Opening Unreal (added 2026-09-24)
`scripts/unreal_launcher.sh` (app menu: **Unreal Launcher**, `~/.local/share/applications/unreal_launcher.desktop`) — menu for UE 5.4 / 5.2, our project or the project browser; refuses to open a project twice; warns if a simulator holds the RPC ports; logs to `~/hercules_ws/launcher_logs/`. CLI: `scripts/unreal_launcher.sh 54|54-browser|52|52-browser`.

### Which Python for what (verified 2026-09-25)
| Task | Interpreter | Why |
|---|---|---|
| anything talking to the simulator (capture, survey, status, check) | `/home/holetown/hercules_ws/herculesvenv/bin/python` | only one with `hercules_cosysairsim`; no scipy/torch/matplotlib |
| datasets, `loro_cv.py`, `bootstrap_eval.py` | `/home/holetown/ros2_env/bin/python3` (the terminal's default `python3`) | the 2026-09-24 eval `config.json` files record numpy 2.2.6, and this is the only env with numpy 2.2.6 plus torch 2.10 + transformers 5.17 (herculesvenv also has numpy 2.2.6, but no torch) |
| plots (`plot_round_results.py`) | `.venv-terrain/bin/python` | system matplotlib is broken against NumPy 2 |
| Graphify | `/home/holetown/.local/share/graphify-venv/bin/python` | |
`tools/rae` picks these automatically (`RAE_ML_PYTHON` overrides the ML one). `plan_routes_from_topview.py` needs scipy, so it cannot run under herculesvenv.

### `rae` — the everyday command (added 2026-09-25)
`rae help` lists everything; guide: `docs/USER_GUIDE.md`; implementation: `tools/rae` (symlinked in `~/.local/bin`). Motion sub-commands (`drone up`, `husky turn`, `survey`, `capture`) only act on the simulator and refuse if the simulator does not answer. `rae check` never overwrites an existing `check.json` (a test run once rewrote a cited, tracked one) — re-checks go to `check_<stamp>.json`.

### An idle standalone simulator takes most of the GPU (2026-09-26)
The UE 5.4 standalone simulator keeps rendering at full rate when nothing is happening: `nvidia-smi pmon` showed it at 80–95 % SM while model training got 15–31 %. **Rule:** once captures are finished, stop it (`rae sim stop`) before GPU training; conversely, never train during captures (the simulated IMU updates once per rendered frame, so GPU load changes the labels). After stopping it, training ran alone; utilisation stays moderate (16–44 %) because the positive-control datasets are small (a few hundred patches), so steps are data-loading bound.

### Downloading the field dataset release on the desktop (2026-09-28)
The cleaned outdoor dataset is a **private GitHub release** (`field-outdoor-s1-20260926`, 678 MB); the download command
is `gh release download field-outdoor-s1-20260926 -R mrknowZ/Resource_aware_robotics_SAFiR_Lab`. On the desktop it
failed: `gh: command not found`, and git uses SSH (`git@github.com:…`) with no HTTPS token, so neither `gh` nor
`curl` can fetch release assets. **Fix (user action):** install `gh`, then run `gh auth login` once. Download into
`datasets/field/20260926_jackal_outdoor_s1/` (not tracked by git) and run `sha256sum -c SHA256SUMS.txt`.

### Auditing the physical Jackal from the desktop (2026-09-28)
The desktop (eduroam) cannot reach the robot (192.168.131.1; field laptop 192.168.131.100 on Ethernet). Live checks must run on the field laptop. The best offline evidence is the 2026-09-14 stationary bag `/home/holetown/jackal_field_validation_06c944c/rosbags/20260914T185302Z_j100_0751_stationary_final` (sha256 6747fd74…). Analyse bags read-only with `scripts/field/bag_signal_audit.py` and `scripts/field/bag_tf_dump.py` (source `/opt/ros/humble/setup.bash`). Findings: `docs/SIGNAL_AUDIT_2026-09-28.md` (IMU 50 Hz → label band ≤ ~20 Hz while the recording config still says 1–30 Hz; BMS current positive while discharging; GNSS no fix; no camera or point cloud in that bag).

### Background tasks of a Claude session are killed after ~30 min (2026-10-01)
- **What happened:** a 2–3 h model evaluation started with the Bash tool's `run_in_background` was killed after ~30 min
  ("stopped after reaching its background time limit"); every child training process died with it.
- **Fix:** start long jobs detached: `setsid nohup bash run.sh > run.log 2>&1 < /dev/null &`, then find the real python
  PID (`ps -eo pid,etimes,args | grep '[l]oro_cv'`) and watch `run.log` (Monitor tool, re-armed every 30 min).
  `loro_cv.py`/`split_cv.py` cannot resume (they refuse an existing work folder), so a killed run restarts from zero.
- **Evidence:** `results/20261001_bev_vs_drone/WORKLOG.md` step 13.

### `rae rviz stop` left the adapter, mapper and rviz2 running (2026-10-02, fixed the same day)
- **What happened:** the first `rae rviz stop` printed "stopped (SIGTERM)" but `hercules_readonly`, `terrain_mapper` and
  `rviz2` kept running as orphans (parent PID 2532), still polling the simulator.
- **Why:** `rviz_start` used `setsid nohup … &`; bash starts `&` jobs with **SIGINT ignored**, so `ros2 launch` ignored the
  SIGINT; the SIGTERM fallback then killed only the launch process, not its children.
- **How found:** `ps` after the stop, then `/proc/<pid>/status` SigIgn of the processes.
- **Fix:** start with `setsid -f nohup …` (no `&`; launch SigIgn `0x1001001`, SIGINT not ignored); `rviz_pids` also
  matches the adapter, mapper and rviz2 by their own command lines, so orphans are found; stop = SIGINT to the launch,
  then SIGTERM, then SIGKILL to every matched PID. **Evidence:** start → stop "RViz stopped (SIGINT, 1 s)", no process
  left; `results/20261001_step3_outcome_drives/WORKLOG.md` Step 8.

### `pkill -f <script>` inside a one-line command kills that command's own shell (2026-10-02)
- **What happened:** `pkill -INT -f drone_follow.py; sleep 2; run_drive_test.sh ...` exited 1 at once, no log written.
- **Why:** `pkill -f` matches full command lines; the agent's `bash -c '... drone_follow.py ...'` wrapper contains the
  pattern, so pkill signalled its own shell (same cause as W6's "spurious GPU-guard pauses" from `pgrep -f`).
- **Fix:** stop processes by PID (`pgrep -f` → check → `kill <pid>`), or a pattern that cannot match the caller
  (e.g. `pkill -f '[d]rone_follow.py'`). Evidence: `results/20261002_paper_completion/WORKLOG.md` (E4 drive start).

### Screen video stopped after 0.8 s: X BadMatch in X_ShmGetImage (2026-10-06)
- **What happened:** the model-demo video `experiments/20261006_193947_model_demo_video/demo.webm` holds 0.8 s; the
  drives ran 3 min. `demo.gst.log`: `X Error … BadMatch … X_ShmGetImage`.
- **Why:** `tools/record_sim_screen.sh` captured the Unreal window by xid; XShmGetImage on a window fails with BadMatch
  when the window is moved, resized, minimised or partly off screen during the recording (the user had RViz open and
  was switching windows). gst-launch then exits, and the script did not notice.
- **How found:** gst log + `gst-discoverer-1.0` duration; an 8 s re-test by xid on the untouched window worked.
- **Fix:** capture the window's screen rectangle from the root window (`ximagesrc startx/starty/endx/endy`), which
  cannot hit that error, and check the recorder is still alive 2 s after start. **Caveat (both methods):** whatever is
  on top of that rectangle is recorded — a re-test recorded a chat window that covered the simulator (deleted). Keep
  the simulator window on top while recording. Evidence: 7 s 960×540 test file after the change.

### Software-health audit: pytest collection, metadata and evidence boundaries (2026-10-11)

- **What happened:** combined offline pytest failed collection on duplicate DINO test names; switching to importlib
  produced 42 package-import setup errors. Recording metadata still said 1–30 Hz; calibration accepted invalid values;
  paired dataset generation could overwrite manifests; front cutter silently zipped unequal session lists. Field README
  incorrectly described all tools as passive despite the human-only lane driver.
- **Why:** pytest 6.2.5 import semantics, stale metadata/docs, missing preflight validation and reusable output folders.
- **How found:** baseline logs, AST/source review, 13 failing new boundary cases, and historical artifact replay.
- **Fix:** documented split pytest invocation in scripts/tests/README.md; recording band now 1–20 Hz (future metadata only);
  finite six-value v1 calibration with legacy defaults preserved; paired outputs require a fresh prefix; unequal front
  session lists fail before I/O; lane driver exception explicit. The 30 Hz negative test now sets its band explicitly,
  independent of current defaults; 1–20 Hz still does not certify research readiness.
- **Evidence:** `results/20261011_code_health_audit/`: 390 baseline tests pass after harness recovery; 406 final pass,
  2 skip, zero final failures; 88 historical hashes unchanged. One real raw Mz window, one real LiDAR patch, all nine
  paired drone model/seed RMSE/MAE results and two offline real-map routes reproduced. Full image recut not rerun.
- **Environment:** nvidia-smi fails NVML driver/library mismatch, but PyTorch CUDA tensor arithmetic passed. No system
  changes. Existing tests explicitly use CPU fixtures; real golden checks are bounded NumPy routines with no GPU path.
- **Remaining:** generic Mz API can accept above-Nyquist bands; several output writers still overwrite; DINOv3 revision
  pinning and full spatial-footprint leakage audit incomplete. See FINDINGS.md; never infer PASS from a green exit alone.
- **Git:** user specifically forbade commits/pushes for this review; changes left uncommitted.

## UE 5.2 removed to free disk space (2026-10-13)
- **What happened:** the root disk was at 100 % with 17 GB free, and the old UE 5.2 engine was no longer used.
- **Cause:** two Unreal engines were installed side by side: UE 5.2 (57 GB) plus its 21 GB installer zip, and the
  UE 5.4 engine used by `rae sim australia`.
- **How found:** `du -sh ~/hercules_ws/*` and `df -h ~`. The user asked for the removal and chose "engine +
  installer zip".
- **Fix:**
  - Deleted `~/hercules_ws/UE_5.2` and `~/hercules_ws/Linux_Unreal_Engine_5.2.1.zip`.
  - **Kept `~/hercules_ws/HERCULES`.** `HERCULES54` is a git worktree of it (`git -C HERCULES worktree list`), and
    `scripts/run_australia_simulation.sh`, `sim_status.py` and `start_cesium_sim.py` use its `ros2/install` and
    `PythonClient`. Deleting it would break the 5.4 simulator.
  - Updated the scripts: `rae unreal 52` and `rae sim start --ue 52` now stop with a clear message,
    `unreal_launcher.sh` offers only 5.4, and `start_cesium_sim.py` defaults to UE 5.4 + `HERCULES54`
    (`CityMapCalibrated.umap` exists there).
- **Evidence:** free space went from 17 GB to 93 GB (`df -h ~`); `bash -n tools/rae`; `rae unreal 52` prints the
  removal message.
- **Limit:** `ue54_parity_probe.py` (5.2 vs 5.4) cannot be rerun. To get 5.2 back, re-download it from Epic.

## Old UE 5.2 `HERCULES` checkout removed; `HERCULES54` made standalone (2026-10-13)
- **What happened:** the user asked to remove everything related to UE 5.2 (the old checkout took 12 GB).
- **Cause:** it could not simply be deleted.
  - `HERCULES54` was a git worktree whose history lived in `HERCULES/.git`.
  - `scripts/run_australia_simulation.sh` sourced `HERCULES/ros2/install`.
  - 16 scripts and 3 ROS nodes imported `HERCULES/PythonClient`.
- **How found:** `git -C HERCULES worktree list` and a grep for `hercules_ws/HERCULES/` (2026-10-13).
- **Fix:**
  1. All paths now use `HERCULES54` (commit `a286d5a2`). The `HERCULES54/PythonClient` copy is a superset
     (it adds the wheel-energy fields).
  2. Rebuilt the ROS bridge in `HERCULES54/ros2` with `colcon build` (11 packages, conda stripped from PATH).
  3. The user copied `HERCULES/.git` into `HERCULES54/.git` (taking the worktree's HEAD and index, removing
     `worktrees/`), then deleted `HERCULES`.
  4. The unpushed branches `substep-energy` and `wheel-energy-counters` were pushed to `mine`.
- **Evidence:**
  - Live test before the deletion: `rae sim australia` reached READY with Drone1 and Husky1 up; the bridge
    published Husky odom, LiDAR and `/map` at 1.6 Hz (the documented 5.4 rate).
  - After the deletion: `git -C HERCULES54 status` is clean on `substep-energy`, which is on `mine`, and
    `ros2/install/setup.bash` exists.
- **Rule:** `HERCULES54` is now the only simulator checkout. Historical docs and results that mention
  `~/hercules_ws/HERCULES` or `UE_5.2` describe the past, not current paths.

## Live explorer view in RViz: `rae explore` (2026-10-15)
- **What:** `scripts/explore_live.py` publishes the following in frame `lake_map` (NWU) on `/explore/*`, with
  transient-local QoS: the map, the discovered area, frontier candidates and their paths coloured by score (rejected
  ones grey, with the reason), the chosen path, the robot, its track, and battery/area text. Without `--offline` it
  drives each leg in the simulator and logs predicted vs measured time and energy.
- **Pitfalls found while building it:**
  - RViz markers need float `scale` values: an int 0 raised "The 'y' field must be of type 'float'".
  - The turn before a leg must use `path_follow.PathFollower.initial_heading()`, the heading `rae capture` checks
    (± 10°). A 3 m look-ahead heading was 107° off on a grid path, and the capture refused.
  - A finished run's markers vanish from RViz with the publisher, so the tool now holds the final picture
    (`--hold-s`).
  - `ros2 topic list/echo` hung on a stale daemon. Use `--no-daemon`, or a small rclpy subscriber.
- **Evidence:** offline B4 from L8 with 60 kJ returned home, 0 water, 5129 m². The live run
  `experiments/20261015_151457_explore_B4/` drove 2 legs: time 26.8 / 22.4 s against 20.8 / 20.5 s predicted;
  energy 3.18 / 2.47 kJ against 2.62 / 2.83 kJ.

## Online-learning explorer: per-leg measurement pitfalls (2026-10-15)
- `trajectory_outcomes.py --out DIR` refuses a DIR that already exists. Create only the parent. The failed run is
  kept as `experiments/20261015_172809_explore_B4_ontest_FAILED_outcomes_dir`.
- "Returned home" must be a distance test (≤ 3 m). The robot never stops on the exact start cell.
- A leg can get STUCK on a path the map called drivable (`experiments/20261015_152550_explore_B4/legs/leg14_stdout.txt`:
  no progress at throttle 0.85). Such legs are flagged and kept as outcomes, but not learned from.
- Recording: `scripts/record_screen.py` (PIL ImageGrab, display :1, 1 fps, about 240 KB/frame at 0.75 scale); ffmpeg is
  now installed for MP4.

## Source organization and status drift (2026-10-16)
- **What happened:** current summaries said no explorer/resource monitor existed, while newer code and offline results were present; newer packages lacked README navigation.
- **Why:** dated summaries and manually maintained script tables did not track the October 14–15 additions. Flat scripts also depend on sibling imports and `__file__` depth, making bulk moves unsafe.
- **How found:** fresh Graphify navigation, complete source-text/AST inventory, source inspection of `world.py`, `explorer.py`, `online.py`, and direct recount of the existing mission CSV.
- **Fix:** added `rae structure`, a generated folder/symbol/import index, folder guide and missing READMEs; moved two location-independent tools with compatibility symlinks; corrected current status without changing scientific code or historical evidence.
- **Open discovery:** B4 defines a compute weight but `decide()` does not subtract compute cost; visibility is ray-cast and energy modelled. These remain research gates, not organization fixes.
- **Evidence:** `docs/audit/REPOSITORY_STATUS_2026-10-16.md`; `results/20261016_repository_audit/` (32 passing tests, mission recount, simulator snapshot, preservation/compatibility checks). No deletion.
- **Preservation check finding:** Graphify rebuild moves the old tree to `/tmp/graphify-previous-*/graphify-out` and can omit old cache/wiki files. Restored all 16 omitted tracked files from that preserved tree; `graphify-out/PRESERVED_HISTORY.md` labels them historical. Final preservation check passed for 10,158 prior tracked regular files.

### Explorer RViz view now shows slope and obstacles (2026-10-18)
- **What:** user asked for an RViz view with slope, obstacles and path. `scripts/explore_live.py` publishes
  `/explore/slope` (green 0° → red at the 15° gate, magenta above), `/explore/obstacles` (trees, 1.5 m columns),
  `/explore/blocked` (land the static risk gate blocks); displays added to `config/rviz/explore.rviz`.
- **Pitfall avoided:** each layer has its own transient-local depth-1 topic; two markers on one latched topic would
  show only the last to a late-starting RViz.
- **Run:** `rae explore rviz`, then `rae explore --policy B4 --budget-kj 40 --area centre --offline` (no simulator)
  or without `--offline` with Lake_Showcase running. Evidence: `results/20261018_lidar_area_check/rviz_slope_obstacles_path.jpg`.

### 3D height-coloured terrain view: `rae rviz start --height` (2026-10-19)
- **What:** user asked for an RViz view like a height-coloured LiDAR + terrain surface picture. `terrain_geometry`
  already had the 3D orbit view; added `surface_mesh(..., colour='height')` (node parameter / launch arg
  `mesh_colour`), launch arg `rviz_config`, and `rviz/terrain_3d.rviz` (LiDAR on, 3 px, camera further back).
  Default `rae rviz start` is unchanged (slope colours). Test: `test_height_colour_mode_runs_blue_low_to_red_high`.
- **Pitfall:** RViz AxisColor with auto bounds spans the whole cloud (trees up to +1 m), so the ground was one colour.
  Live sample at the Lake spawn (`terrain_map` frame): ground z −0.6…0.0 m (median −0.37). Fixed −0.8…0.0 m. On flat
  ground the rings still look similar in colour; that is the terrain, not a bug.
- **Evidence:** `results/20261018_lidar_area_check/rviz_3d_height_lidar.jpg`.

### Husky and drone models in the 3D RViz view (2026-10-19)
- **What:** `terrain_geometry.hercules_readonly` (read-only) also publishes `/sim/vehicles`: the Husky as the Clearpath
  A200 meshes (`clearpath_platform_description`: base, yellow top chassis, wheels at ±0.256/±0.2775 m) placed on the
  median LiDAR ground 0.8–3 m around it, and Drone1 as the Gazebo Fuel X3 UAV mesh at true size, with a height label.
- **Pitfall:** `simGetVehiclePose` is per-vehicle origin; the drone needs the settings.json spawn offset
  (Drone1 − Husky1 = (3, 0, −1) m), as in `scripts/drone_follow.py`. Checked live: drone marker 3.0 m ahead,
  10.1 m above ground, matching `rae status`.
- **Licence:** the X3 mesh is read from `~/.gz/fuel/...` (not copied into the repo; no licence in its model.config).
  Missing file → a blue sphere instead.
- **Evidence:** `results/20261018_lidar_area_check/rviz_husky_model.jpg`, `rviz_drone_model.jpg`;
  tests `test_vehicle_markers.py` (22 terrain tests pass).

### 3D view: finer terrain cells need more LiDAR history, not just a smaller grid (2026-10-19)
- **What:** user asked for smaller, smoother 3D terrain cells. 0.2 m cells (same 2 s buffer) gave a ring pattern.
- **Cause:** fewer returns per small cell; standing still, a 16-beam LiDAR only hits rings at any cell size.
  A 4×4 display subdivision took ≈ 1.9 s per update (Point/ColorRGBA objects) and the mapper rejected clouds
  ("stale tracking transform").
- **Found by:** `results/20261019_terrain_cell_size/` replay (coverage within 10 m: 0.4 m/2 s 71 %, 0.2 m/2 s 47 %,
  0.25 m/6 s 74 %); stale-warning count per log.
- **Fix:** `config/terrain_3d.yaml` (0.25 m, 6 s, 0.5 Hz) for `rae rviz start --height`; `surface_mesh(subdiv)`
  vectorised, default 1. The surface fills in only while the Husky drives.

### `rae clean`: stop leftover processes before a fresh start (2026-10-19)
- **What:** user wanted one command to clear orphans (e.g. a `resource_logger.py` left running for 2 days by the
  failed 2026-10-17 explorer demo). `scripts/clean_processes.sh` (`rae clean [--yes]`) matches program/script names,
  skips its own shell and parents; SIGINT → SIGTERM (10 s) → SIGKILL (5 s).
- **Pitfall found:** passing the name list as `awk -v names=...` made awk match itself ("1 left", SIGKILLed its own
  awk). Fix: pass the list through the environment. Tested with a dummy `record_screen.py`: listed, stopped, 0 left.

### Explorer RViz: candidate paths dashed, chosen path solid (2026-10-19)
- **What:** user asked to see every candidate path the inputs produce and which one is picked. `explore_live.py`
  now draws feasible candidates as dashed lines coloured by utility, rejected ones as grey dots, the chosen one solid
  yellow with "CHOSEN (best utility)". Labels "#rank U / time s / energy kJ" only for the top 5 (with ~40
  candidates full labels overlapped). U = area gain minus time, energy and vibration terms (`ml/exploration/explorer.py`),
  so "best utility" is the lowest combined cost for the area gained.
- **Run:** `rae explore rviz`, then `rae explore --policy B4 --budget-kj 40 --area centre --offline` (no simulator).

### `rae dashboard`: live simulator readings in a web page (2026-10-19)
- **What:** `scripts/dashboard/sim_dashboard.py` (herculesvenv) polls getImuData / getCarState / simGetVehiclePose at
  10 Hz (read-only) plus CPU/RAM (/proc), CPU temp (hwmon) and GPU (nvidia-smi); `sim_dashboard.html` draws tiles and
  60 s charts at http://localhost:8765. herculesvenv has no psutil, so /proc is read directly.
- **Pitfalls:** the server reads the HTML once at start: restart it after editing the page. Near-constant signals
  need a minimum axis span, or the axis zooms into noise ("0.00 / −0.00" labels).
- **Note:** "vertical vibration" there is the 1 s std of z-acceleration, a live indicator, not the Mz label.

## Input/output contract fixed; documents aligned (2026-10-21)
- **What happened:** documents described the predictor with different output lists. Some put bumpiness Mω under
  traversability and gave energy in J only. The height map was sometimes treated as an extra input. The user had to
  ask where area and gyro were.
- **Cause:** the list grew with each study (Fortin labels, D-016, D-017) and was never pinned in one place.
- **Fix:** D-018 (`docs/status/DECISIONS.md`) fixes exactly 4 inputs and 5 outputs. The canonical definition, with
  measurement and status per item, is `docs/field/PAPER_INPUTS_OUTPUTS.md`. Aligned:
  - README, AGENTS.md, RESEARCH_SCOPE, PROJECT_PLAN, PHASES, plans/README, CURRENT_STATUS, docs/README, CODEBASE_MAP,
    STRUCTURE, field READMEs, the flowchart (`docs/diagrams/11_supervisor_io_flow.*`), and the ml READMEs;
  - the explorer input sheet and RViz text (remaining battery, outputs 1–5);
  - the predictor viewer text.

  The unused compute weight `C` was removed from `DEFAULT_W`, so scores are unchanged.
- **Rule:** dated plans, reports and results keep their original wording. Where they differ, D-018 wins. New work
  reports every one of the 5 outputs.
- **Evidence:** `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 ros2_env python -m pytest ml/exploration/tests ml/energy` → 34 passed.
  The input sheet and the viewer panel were re-rendered and checked by eye.
- **Pytest note:** plain `pytest` in `ros2_env` fails on the `launch_testing` plugin hook. Use
  `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`.

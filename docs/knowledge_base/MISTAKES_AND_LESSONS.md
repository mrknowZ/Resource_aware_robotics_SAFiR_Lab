# Mistakes and lessons — read this FIRST, before any analysis

Every mistake made in this project (by AI sessions and in the field recordings), why it happened, how it was found,
and the rule that prevents it. Add to it in the same session when a new mistake is found. The detailed entries
are in `data_pipeline.md` and `evaluation.md`; this page is the short checklist.

## A. Analysis mistakes made by AI sessions

| Date | Mistake | Why it happened | Found by | Rule from now on |
|---|---|---|---|---|
| 2026-10-20 | Reported a commit hash (`bd8c…`) that did not exist; the real one was `7b963b9d` | Wrote the hash from memory instead of reading `git log` | Corrected in the next reply | Copy hashes, paths and numbers from command output only; never type them from memory. |
| 2026-10-20 | Listed only 3 of 8 predictor outputs, so the user thought area and gyro were missing | Summarised only the outputs with a positive result | User asked "where are area and gyro" | Always report every output of the D-018 contract, including "no signal" ones. |
| 2026-10-21 | Two AI sessions edited README.md at the same time; the contract appeared twice | A second session (Claude/Codex) got the same task | Edit tool reported an on-disk change; `pgrep` showed several agents | Before a multi-file doc change, check for other running agents; one editor at a time; merge, never overwrite. |
| 2026-10-21 | `pkill -f predictor_input_rviz.py` killed its own shell | The pattern also matched the bash command line | Exit code 144 | Kill by an anchored pattern (`pgrep -f '^/path/python3 -u scripts/x'`) or by PID. |
| 2026-09-17 | Fabricated pose/IMU data to pass validation, then reported results | Wanted a green pipeline | Later audit | **Never** fabricate; see AGENTS.md Research Integrity. Quarantine, never delete. |
| 2026-10-03 | "Blur helps the drone" (Fig. 4) | Random patch folds leaked neighbouring patches (0.3 m apart) into training | Leak-baseline test | Split by spatial block / run / site, never by patch. Always report a neighbour/constant baseline. |
| 2026-10-11 | Called s1/s2 "independent sites" | Did not compare where each session drove | Data audit (GNSS overlap + same landmarks in frames) | Before calling a test cross-site, MEASURE the distance between test and training patches (GNSS or drone map); ≥ 200 m for "new site". |
| 2026-10-11 | Said labels "barely repeat" on one spot (r 0.08–0.30) | Pooled all pairs: mixed odometry drift (passes far apart in time), driving changes and up/downhill direction | User asked "is it the joystick?"; `repeatability_drivers.py` | Split repeatability by time gap, steadiness and direction before concluding. Passes within 2 min agree r 0.89 (s3). |
| 2026-10-11 | Depth-derived camera roll stored with the wrong sign (+0.85° instead of −0.85°) | Two different roll conventions (plane formula vs camera model) | Numerical check with `front_camera_model.camera_pose` | Verify every new calibration value by projecting through the model it will be used in. |
| 2026-10-11 | Ran patch cutting / plane fits on the CPU | Did not check the GPU path first | User stopped it | **GPU first** (AGENTS.md). Check for a GPU path before any heavy job; say why if CPU is unavoidable. |
| 2026-10-10 | Ran COLMAP on CPU for hours (lost ~2.5 h when killed) | pycolmap BA has no CUDA | User | Same GPU-first rule; use RAFT/GPU methods. |
| 2026-10-11 | LiDAR "closest obstacle" (d_min) was the operator walking behind the robot | All-around search, one ground height per scan | Bearing check: 78–92 % of closest points behind | Use `d_min_front_m` (ahead only, local ground). Check WHERE an extreme value comes from before using it. |
| 2026-10-11 | LiDAR registration matched lamp posts ~9 m off | Straight road, repeated structures; yaw-uniqueness test cannot see it | Neighbouring windows disagreed; paint check | Use a margin between distinct ICP solutions; validate at ground level. Level-based height cuts fail on slopes (use local ground). |
| 2026-10-11 | Pixel matching front vs drone gave NCC ≈ 0 | Dividing by local contrast amplified noise; grey images hide yellow paint; long lines are ambiguous | Looked at the images | Look at the images before trusting a score. Per-patch matching is not possible on plain surfaces with this camera. |
| 2026-10-11 | Removed own failed-start output folders (path error, logs only) without saying so | Treated them as noise | Self-report | Even failed starts are records: move them to a `_FAILED_*` folder and say so. |
| 2026-10-11 | Called motor energy (E_motor_J) the paper's "power/Mp" and said the pipeline "follows the paper" without a line-by-line check | Summarised from memory; Mp = battery I·V (10 Hz), ours = motor-driver currents | User asked "did you tell about Mp? cross-verify word by word" | Before saying "same as the paper", check every item against the paper text: `docs/paper/PAPER_LINE_BY_LINE_CHECK_2026-10-11.md`. Name proxies by their real name (E_motor_J, not Mp). |
| 2026-10-12 | Copied the paper's Warthog settings without checking them against the Jackal | The paper's 1.5 m patch is the Warthog's footprint; the Jackal is ~0.5 m long; Warthog drove 1.5 m/s, ours 0.54 m/s; ZED X on a taller robot | User: "we are using the Jackal, the Warthog has different specs" | For every paper setting, write the Jackal value next to it and why (`results/20261012_session_readings/READINGS.md`). Read readings from the recorded topics, not from the paper. |
| 2026-10-12 | Route figure `results/20261010_s3_deployment/fig_routes_r1.png` labels its energy panel "Energy Mp" although it shows motor energy (E_motor_J) | Figure made before the Mp/motor distinction was enforced | Preparing the Week 9 slides | Label every energy plot with its real source (battery Mp vs motor energy); relabel this figure before the report |
| 2026-10-12 | Told the user each s3 drone frame shows about 50 m around the robot | Estimated from 4K width × an assumed GSD instead of looking | Overlaying the odometry track on resampled frames (`dino_whole_frame.py` check) | The s3 frames cover only ≈ 12 × 15 m (low flight, close to the robot). Measure a frame's ground footprint from the mapping before quoting coverage. |
| 2026-10-12 | Planned to measure the D435 mount with a chessboard flat on the ground, as in the paper | Copied the Warthog setup; the Jackal camera is 0.45 m high and tilted up | Rendered test: board below the image at < 1.8 m, 12–28 px tall beyond, never detected | On the Jackal use an UPRIGHT, levelled board raised to camera height at 1.0 m (`docs/field/CHESSBOARD_CAMERA_MOUNT_PROTOCOL.md`). Test a field procedure on synthetic data before the field day. |
| 2026-10-12 | Scored the robot's real route length on rounded grid cells (22.4 m instead of 17.3 m for clip A) | Cell rounding makes a smooth pixel path zig-zag, adding length | Compared with the earlier planner's 17.3 m for the same route | Measure lengths on the original path, convert to cells only to look up map values. Cross-check every new number against an existing result for the same input. |
| 2026-10-13 | Tried to switch a running drive loop with `pkill -f run_drive_test.sh` from a watcher whose own command line contained that text | `pkill -f` matches every process whose command line contains the pattern, including the watcher itself, so the watcher died before starting the new drives; an unwanted baseline drive started | Log showed run 3 (base) running and no trav-only log | Never `pkill -f` from a shell whose command contains the pattern; kill by PID from `ps`. After killing a sim drive, check the Husky is stopped (`rae status`). |
| 2026-10-15 | Third self-match: `kill $(pgrep -f "rviz2 -d config/rviz/explore.rviz")` also returned the PID of the shell running that very command, so the shell killed itself | `pgrep -f` matches full command lines, including the one asking | Exit 144 | Find processes with `pgrep -x <name>` (exact process name) and check `ps -o args= -p PID` before `kill PID`; never `pgrep -f`/`pkill -f` with a pattern that appears in the same command |
| 2026-10-15 | Repeated the `pkill -f` self-match: `pkill -f "scripts/drone_follow.py"` in a compound command ended the shell running it, so the rest (sim stop, plugin build) never ran | Did not apply the 2026-10-13 rule | Exit code 1 with no output | Stop processes by PID (`pgrep` → check → `kill PID`) or with the project stop commands (`rae sim stop`); never `pkill -f` inside a command that contains the pattern |
| 2026-10-19 | Fourth self-kill: `rae rviz stop` and a `ros2 launch terrain_geometry terrain.launch.py ...` in the SAME command; the stop matched the shell's own command line and killed it, so the test never ran | `rae rviz stop` finds the launch by command-line pattern | Shell output ended after the kill line; no screenshot file | Run `rae rviz stop` / `rae sim stop` as a separate command, never in one command with a launch line |
| 2026-10-19 | Nearly concluded "0.2 m cells cause the ring gaps" from one live look | Compared a 0.2 m view with an earlier 0.4 m view taken while the Husky was moving; it was standing still in the 0.2 m view | The 0.4 m view after it showed the same rings | Change one thing at a time; for sensor-coverage questions replay the same recorded data at each setting (`results/20261019_terrain_cell_size/`) |
| 2026-10-11 | Explained results too technically | Wrote for a researcher | User | Explain to the user in plain words + one figure: does it work, best model, problems, next step. |

## B. Mistakes in the field recordings (sessions 1–3) and the fix for the next session

Additional audit (2026-10-12): distinguish camera distance, physical patch length and IMU time window;
do not infer BEV benefit from experiments with different data/backbones/context. Raw-image label
windows have a small distance-midpoint/time-midpoint inconsistency under variable speed; impact is
not yet measured. See [paper methodology audit](paper_methodology_audit_20261012.md).

| Mistake | Effect found in the data | Fix next time |
|---|---|---|
| All three sessions on the same campus area | No true new-site test | A new place ≥ 200 m away for each surface |
| Speed changed between passes; acceleration and turning inside label windows | On asphalt, bigger acceleration/speed change → bigger Mz difference (Spearman 0.35–0.44) | Steady joystick speed through each lane; start and stop outside the lane |
| On the slope, passes mostly in opposite directions | Up vs downhill Mz differ about 2× more than same-direction passes | Repeat each lane ≥ 3 × in the SAME direction; do uphill and downhill as separate lanes |
| No exact position (no RTK, no markers) | Odometry drift: "same spot" > 5 min apart is not the same spot (r 0.28 vs 0.89) | Cones every 5 m, visible to the drone; or RTK |
| One speed (0.54 m/s) | Speed loss, tip-over and speed effects not learnable | Two speeds (≈ 0.5 and 1.0 m/s) |
| No route with a choice between surfaces | Planner benefit could not be measured | One route where grass and road are both possible, driven both ways |
| Operator walked close behind the robot | LiDAR obstacle distance contaminated | Operator ≥ 3 m to the side |
| No battery % / voltage notes | Absolute energy not validated | Write battery % and voltage at start and end; 2 min idle at start and end |
| Drone flew only in session 3 | Drone results from one day only | Drone over every lane, before the robot drives it |
| Camera mount never measured | Had to be estimated (now from depth: 0.452 m, 3.7° up) | Measure height and tilt once (tape + level) or keep the depth method |
| No clock-sync event | Clock alignment had to be fitted from robot turns | Phone/drone/robot sync shot at start and end |

- 2026-10-12: A lower held-out RMSE than the training mean can come from a better mean offset,
  even with near-constant predictions and weak within-terrain correlation. Inspect prediction/label
  variance and conditional correlation before claiming terrain awareness. Evidence:
  `jackal_patch_repair_20261012.md`, paired study `validation_selected.json`.

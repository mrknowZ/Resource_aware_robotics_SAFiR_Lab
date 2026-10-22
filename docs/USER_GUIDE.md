# User guide — running the project yourself with `rae`

Written 2026-09-25. `rae` is one command for the everyday tasks: look at the simulator, open Unreal,
start/stop the simulator, lift the drone, turn the Husky, survey, capture, check, build a dataset,
evaluate, and back up. It runs the project's existing scripts and **prints the exact command before
running it**, so you can always see (and copy) what happened. How it is built: [`tools/README.md`](../tools/README.md).

```bash
rae help                 # all commands
rae capture --help       # one command, with an example
```

`rae` works from any folder (it is linked into `~/.local/bin`). If a terminal says `rae: command not
found`, open a new terminal, or use the full path `/home/holetown/resource_aware_exploration/tools/rae`.

**Safety.** Everything is **simulation only**; nothing talks to a physical robot. Only `drone up`,
`husky turn`, `survey`, `capture` and `sim start` move vehicles. `rae sim stop` stops only a standalone
simulator, never an editor window.

---

## 1. All commands

| Command | What it does | Output folder |
|---|---|---|
| `rae status` | Read-only: Unreal processes (editor or standalone), RPC ports, Husky pose/heading/speed, drone height above the Husky. Warns about a crashed Unreal or corrupted kinematics | — |
| `rae unreal 54` | Open the UE 5.4 editor on our 5.4 project (`54-browser` too; no choice = menu). Adds `r.Vulkan.KeepSwapChain=0` so Fab downloads do not crash the editor. UE 5.2 was removed 2026-10-13 | editor log: `~/hercules_ws/launcher_logs/` |
| `scripts/run_australia_simulation.sh` | **Everything for Rural Australia in one go:** simulator, drone up to 10 m, drone follower, RViz, then a PASS/FAIL check. Other modes: `drivecheck` (drive the Husky 3 m, check it and the drone), `bridge` + `teleop` (keyboard driving), `status`, `stop`. | `experiments/<stamp>_sim_start/`, `log/` |
| `rae sim australia` | **The usual start:** Rural Australia (RA01) simulator on UE 5.4, then RViz once it is `READY` (`--no-rviz` = simulator only) | `experiments/<YYYYmmdd_HHMMSS>_sim_start/`, `log/rviz_terrain_<stamp>.log` |
| `rae sim start --ue 54 --map /Game/...` | Start the standalone simulator, land the vehicles on loaded ground, prints `READY` (`--map ra01` = Rural Australia, `--rviz` = then RViz) | `experiments/<YYYYmmdd_HHMMSS>_sim_start/` |
| `rae dashboard` | Live web page (http://localhost:8765) of the running simulator: IMU acceleration and gyro, speed, roll/pitch, drone height, CPU/GPU/RAM/temperatures; read-only, nothing saved | — |
| `rae clean` / `rae clean --yes` | List / stop every leftover simulator, RViz, explorer, logger and bridge process (by program name, never kills itself) before starting again | — |
| `rae sim stop` | Stop the standalone simulator and RViz (`--force` = kill -9). Use it instead of closing the simulator window, which can leave a hung process | — |
| `rae rviz start` / `stop` / `status` | RViz on the running simulator, read-only: live LiDAR, terrain surface and cost map (adapter polls at 5 Hz, never controls a vehicle) | `log/rviz_terrain_<YYYYmmdd_HHMMSS>.log` |
| `rae rviz start --height` | Same, as a 3D view with finer 0.25 m terrain cells (6 s LiDAR history, fills in while driving): terrain mesh coloured by height (blue low … red high) and the LiDAR rings coloured by height (fixed −0.8…0 m, `rviz/terrain_3d.rviz`), plus the Husky A200 and X3 drone models at their simulator poses (`/sim/vehicles`) | `log/rviz_terrain_<YYYYmmdd_HHMMSS>.log` |
| `rae drone up --agl 10` | Get the drone airborne and on station above the Husky | — |
| `rae husky turn -48.2` | Turn the Husky in place to a heading, check it rests | — |
| `rae survey ra01 --alt 60` | Drone up, then photo + depth map from 60 m for route planning | `experiments/<YYYYmmdd>_ra01_survey/C/` |
| `rae capture --heading -48.2 --distance 22 --agl 20 --tag ra01_test04` | Drive straight, drone follows and photographs, IMU logged; then `rae check` | `experiments/<YYYYmmdd_HHMMSS>_ra01_test04_capture/` |
| `rae check <capture> --segments asphalt=1:7,gravel=9:21` | Gates + IMU stats + vibration per distance segment | `check.json` inside the capture (if one already exists: `check_<stamp>.json`; `--overwrite` replaces) |
| `rae dataset datasets/<name> --settings S --capture DIR:RUN:TERRAIN ...` | Build a dataset (`scripts/build_route_dataset.py`) | `datasets/<name>/` |
| `rae eval <dataset.json> results/<name>_eval ...` | Leave-one-run-out evaluation (`scripts/loro_cv.py`) | `results/<name>_eval/` |
| `rae bootstrap results/<name>_eval` | 95 % intervals by run (`scripts/bootstrap_eval.py`) | `BOOTSTRAP.md` in the eval folder |
| `rae figures results/20260924_figures` | The three 2026-09-24 summary figures | the folder you give |
| `rae index` | Rebuild `experiments/INDEX.md` and `results/INDEX.md` | those two files |
| `rae graph` / `rae graph check` | Rebuild / check the Graphify code graph | `graphify-out/` |
| `rae backup "message"` | Commit tracked changes + new small record files, push to GitHub (`--dry-run` first) | git |

Headings: degrees from **north (0)** towards **east (90)**; west is −90, south 180. Positions are
simulator metres, NED: x north, y east, z **down** (a smaller z is higher).

Paths: `rae` always works from the repository folder. For `check` and `figures` a path you type is
first looked up from the folder you are in; for `dataset`, `eval` and `bootstrap` paths are always
relative to the repository folder (`/home/holetown/resource_aware_exploration`).

---

## 2. A typical session, start to finish

```bash
# 0. What is running right now?
rae status

# 1a. Start the standalone simulator (recommended: no editor throttling) and RViz ...
rae sim australia        # = rae sim start --ue 54 --map ra01 --rviz
#     wait for READY (a first launch on a new map can take minutes: shaders compile)
# 1b. ... or open the editor, load the map and press Play yourself
rae unreal 54

# 2. Check the Husky and the drone are there
rae status

# 3. Look at the area from above (drone goes up by itself first)
rae survey ra01 --alt 60
#     -> experiments/<date>_ra01_survey/C/top_scene.png : open it and pick a straight stretch

# 4. Face the Husky along the stretch, then capture it
rae husky turn -48.2
rae capture --heading -48.2 --distance 22 --agl 20 --tag ra01_test04
#     -> experiments/<stamp>_ra01_test04_capture/ ; the check runs automatically

# 5. Look closer at the vibration of two surfaces along the drive
rae check experiments/<stamp>_ra01_test04_capture --segments asphalt=1:7,gravel=9:21 --window-m 2

# 6. Keep the record: update the indexes, then back up (look at the dry run first)
rae index
rae backup --dry-run "RA01 test04: reverse run of the asphalt-gravel stretch"
rae backup "RA01 test04: reverse run of the asphalt-gravel stretch"

# 7. Finish
rae sim stop            # standalone simulator; for the editor: stop Play / close it yourself
```

After several good captures: `rae dataset`, `rae eval`, `rae bootstrap` (section 3).

---

## 3. "I want to …" → run …

| I want to … | Run |
|---|---|
| see whether the simulator is up and where the vehicles are | `rae status` |
| see it as JSON (for a script) | `rae status --json` |
| open Unreal 5.4 to edit a map or use Fab | `rae unreal 54` |
| run the simulator without the editor | `rae sim start --ue 54 --map /Game/CityMapCalibrated` |
| start Rural Australia and RViz in one go | `rae sim australia` |
| watch the explorer pick frontiers and drive (candidates, paths, chosen path, battery) in RViz | `rae explore rviz`, then `rae explore --policy B4 --budget-kj 40 --area centre --step` (Lake_Showcase running; `--offline` needs no simulator) |
| see the predictor input in RViz: UAV photo, height map from the photo alone (Depth Anything) and the true height map, per segment with all measured outputs (offline, no simulator) | `rae predictor` (`--seg ls_L1_v070_r101_k05`, `--zscale 3`) |
| run a Brushify forest map (added 2026-10-14; `Forest` first needs its GameMode Override cleared) | `rae sim start --map /Game/Brushify/Maps/Forest/Woodland --rviz` |
| open / close RViz on the running simulator | `rae rviz start` / `rae rviz stop` |
| stop the standalone simulator | `rae sim stop` (if it hangs: `rae sim stop --force`); also stops RViz |
| lift the drone that sits on the ground | `rae drone up` (higher: `rae drone up --agl 20`) |
| point the Husky north-west along the RA01 road | `rae husky turn -48.2` |
| photograph the area around the spawn point | `rae survey myarea` |
| photograph around where the Husky is now | `rae status` → read `x`, `y` → `rae survey myarea --point C:<x>:<y>` |
| photograph several points | `rae survey myarea --point N:20:0 --point S:-20:0` |
| drive 22 m and record | `rae husky turn -48.2` then `rae capture --heading -48.2 --distance 22 --tag mytest` |
| a wider picture per frame | `rae capture ... --agl 20` (±11.5 m footprint instead of ±5.8 m) |
| hold speed more tightly | `rae capture ... -- --throttle-ki 0.3` |
| stop a capture early | Ctrl+C — the drive stops cleanly and what was recorded is kept |
| know if a capture is usable | `rae check experiments/<stamp>_<tag>_capture` → `RESULT: PASS` |
| compare vibration of two surfaces in one drive | `rae check <capture> --segments asphalt=1:7,gravel=9:21` |
| see vibration every 2 m | `rae check <capture> --window-m 2` |
| build a dataset | `rae dataset datasets/<name> --settings <capture>/airsim_settings.json --capture <capture>:<RUN_ID>:<terrain> ...` (one `--capture` per run) |
| evaluate models | `rae eval datasets/<name>/dataset/dataset.json results/<date>_<name>_eval --seeds 0 1 2 --ridge` |
| get confidence intervals | `rae bootstrap results/<date>_<name>_eval` |
| redraw the 2026-09-24 figures | `rae figures results/20260924_figures` |
| find an old capture or result | open `experiments/INDEX.md` / `results/INDEX.md` (refresh: `rae index`) |
| save my work to GitHub | `rae backup --dry-run "what and why"`, then without `--dry-run` |
| check the code graph after changing code | `rae graph check` (rebuild: `rae graph`) |

### Things `rae` does not wrap (multi-route sessions)

The Cesium route pipeline runs several planned routes in one go. Commands, from the repository folder
(`cd ~/resource_aware_exploration`):

```bash
# plan: obstacle grid + map from a survey point (needs scipy -> the terminal's python3)
python3 scripts/plan_routes_from_topview.py experiments/<date>_<name>_survey/C --ground local
# find the clearest straight lines on that grid
python3 scripts/search_routes.py experiments/<date>_<name>_survey/C/plan_grid.npz --prefix R \
    --out experiments/<date>_<name>_survey/C/routes_found.json
# drive them (simulation only; teleports the Husky to each start). Route names are the ones
# search_routes printed (R1, R2, ...); ':rev' drives a route end -> start
/home/holetown/hercules_ws/herculesvenv/bin/python -u scripts/run_route_session.py \
    --grid experiments/<date>_<name>_survey/C/plan_grid.npz \
    --routes experiments/<date>_<name>_survey/C/routes_found.json \
    --order R1 R3:rev --placement teleport --session <date>_<name>
#     -> experiments/<date>_<name>_session/ + one capture folder per run
```

---

## 4. What each output folder contains

**Capture** — `experiments/<YYYYmmdd_HHMMSS>_<tag>_capture/`

| File | Content |
|---|---|
| `metadata.json` | settings of the run (heading, speed, drone height, lead), frames, frames with the Husky in view, IMU rows, stuck reason |
| `clock_reference.txt` | the shared simulator-clock origin of every stream |
| `capture_stdout.txt` | the terminal output of the drive (the speed gate reads it) |
| `airsim_settings.json` | copy of `~/Documents/AirSim/settings.json` taken by `rae capture` right after the drive (the settings snapshot `rae dataset` needs). If you edited settings.json while the simulator was running, the simulator was still using the old one |
| `check.json` | written by `rae check`: gates, IMU statistics, segments. Never overwritten by default — later re-checks go to `check_<stamp>.json` |
| `Husky1/imu.txt` | IMU, columns `t ax ay az gx gy gz` (333 rows/s, but only ~40–60 genuine updates/s; the rest repeat) |
| `Husky1/pose_world_frame.txt` | Husky pose, columns `t x y z qw qx qy qz` |
| `Drone1/pose_world_frame.txt` | drone pose at each image, same columns |
| `Drone1/rgb/<t>.png` | nadir photos, named by time |

Raw streams (`Husky1/`, `Drone1/`) stay on this computer; only the small record files go to git.

**Survey** — `experiments/<YYYYmmdd>_<name>_survey/<point>/`: `top_scene.png` (photo),
`top_depth.npy` (depth in metres), `top_meta.json` (drone position, height, tilt). Route planning adds
`plan_grid.npz`, `plan_map.png`, and route JSON files.

**Simulator start** — `experiments/<YYYYmmdd_HHMMSS>_sim_start/`: `unreal.log` (Unreal's own log) and
`start_stdout.txt` (the startup steps: ground wait, landing, drone take-off, clock rate).

**Failed capture log** — `experiments/rae_logs/<stamp>_<tag>_capture_stdout.txt`: kept only when a
capture produced no capture folder (for example the drone could not get on station).

**Route session** — `experiments/<date>_<name>_session/`: `session.log`, `session.json` (every run and
its gate result), `routes.json`, `plan_grid.npz`. The 2026-09-24 sessions also hold a copy of the
capture-time `settings.json` as `capture_settings.json`; `run_route_session.py` does not write it, so
save one yourself for a new session (`cp ~/Documents/AirSim/settings.json experiments/<session>/capture_settings.json`).

**Dataset** — `datasets/<name>/`: `build_config.json`, `imports.json`, `acceptance.json` (is it usable:
≥ 10 samples per run, labels vary, labels not driven by speed), `logs/`, `staging/`, `imports/`,
`dataset/dataset.json` + `dataset/patches/`. (Datasets of 2026-09-24 sit under `results/`, see
`docs/knowledge_base/README.md`.)

**Evaluation** — `results/<date>_<name>_eval/`: `protocol.json`, `loro_summary.json`, one `fold_*`
folder per held-out run, and after `rae bootstrap`: `BOOTSTRAP.md`, `bootstrap_summary.json`.

**Weights** — `models/`. **Plans** — `docs/plans/`. **Problems and fixes** — `docs/knowledge_base/`.

---

## 5. Reading `rae check`

```
Gates (scripts/run_route_session.py check_run)
  travel 22.28 m, frames 22, Husky in frame 100%, drone tilt p95 3.91 deg, drone in height band 100%
  ground/reported speed 0.852/0.86 m/s, IMU 60.1 genuine updates/s (10726 rows at 333.4 Hz)
  RESULT: PASS
```

| Gate | Passes when | If it fails |
|---|---|---|
| Husky in frame | ≥ 90 % of photos | drone lagged or was off station |
| drone tilt p95 | ≤ 10° | drone oscillating; photos are skewed |
| drone height band | within ±30 % of `--agl` in ≥ 90 % of photos | drone on the ground or climbing during the run |
| ground vs reported speed | within 10 % | simulator slowed (editor throttling) or wheels slipping |
| genuine IMU updates | ≥ 33 per second | simulator frame rate too low for the 1–15 Hz label band |
| stuck | not stuck | Husky stopped making progress |

Vibration table (with `--segments` / `--window-m`): `n` = genuine IMU updates in the segment,
`acc-z std` = spread of vertical acceleration (m/s²), `Mz` = ln(1 + power of vertical acceleration
between 1 and 15 Hz) — the vibration label the models learn — and roll/pitch-rate std (rad/s). Segment
distances are metres along the drive from its start. The first 2 m (start from standstill) and the
last metres (braking) are always rougher; do not read them as surface. The IMU line above the table
(`acc-z std` over all rows) includes the repeated rows, so it is not the same number as a segment's.

Example (2026-09-24 RA01 asphalt → gravel): asphalt 1–7 m: 417 updates, acc-z std 0.022, Mz 0.00038;
gravel 9–21 m: 834 updates, acc-z std 0.086, Mz 0.00254.

**A PASS means the capture is technically sound — not that a research result is real.** One run is
one run: repeat it, drive it in reverse, and compare with a constant baseline before claiming anything
(`AGENTS.md`, "Research Integrity").

---

## 6. Troubleshooting

Most problems have happened before; details in [`docs/knowledge_base/`](knowledge_base/README.md).

| What you see | Why | What to do |
|---|---|---|
| `rae status`: "CRASHED ... but the process is still there", ports open, no answer | Unreal crashed (e.g. 2026-09-24 18:40: UE 5.4 Vulkan ray-tracing assertion during Play) but the process lingers and keeps ports 41451/41452 | its unsaved work is already lost; end it with `kill <PID>` (then `kill -9 <PID>` after 30 s), start again |
| "RPC ports are open but the simulator does not answer" | Play stopped with the server left listening, a frozen simulator, or still loading | wait a minute, `rae status` again; else stop Play / `rae sim stop` and start again |
| `rae status`: standalone simulator up for hours, RPC ports **closed**; RViz log full of "Request timed out" | the simulator window was closed: UE 5.4 logged "Exiting." but the process hung (2026-10-01) | `rae sim stop` (it also stops RViz); always stop with `rae sim stop`, not the window |
| `rae sim start`: "a simulation already serves RPC" | an editor in Play or another simulator holds the ports | stop Play in the editor, or `rae sim stop`; `rae status` shows which |
| Logged speed ~0.3 m/s although the Husky reports 0.9; drone circling | the **editor throttles itself when its window is not focused** (~3.5 fps) | keep the editor focused, untick Editor Preferences → General → Performance → "Use Less CPU when in Background", or use `rae sim start` (standalone) |
| Sky and void only; waiting for ground forever | Cesium streams **no tiles while paused** | never pause; `rae sim start` uses slow motion instead |
| `rae sim start` exit 2: "ground never streamed" | tiles did not load within the wait; world left in slow motion | `rae sim stop`, start again |
| Husky falls through the world / z keeps growing | teleport or spawn before collision existed | `rae sim stop` and start again (or `client.reset()` in Python); don't place vehicles on unloaded ground |
| `rae status`: "pose and kinematics disagree" | corrupted kinematics after a fall or bad teleport | restart the simulation before capturing |
| Drone sits on the ground | `takeoffAsync` does nothing on these maps | `rae drone up` (it retries, then places the drone at altitude) |
| A survey picture from 0.2 m | the survey tool does not take off by itself | `rae survey` always runs `drone up` first |
| Capture ends with "drone did not settle on station ... nothing captured" | the drone could not hold station within 60 s | `rae status`, `rae drone up`, then capture again; log in `experiments/rae_logs/` |
| `rae capture` refuses: "more than 10 deg away" | the Husky does not face the capture heading; it would curve | `rae husky turn <heading>` first |
| `imu_rows=0` or IMU missing | Play was stopped during the run | don't stop Play/the simulator during a capture |
| Drone orbits at 35–45° tilt | per-tick velocity control (old `drone_follow.py`) | use `rae capture` (glide mode); never run two drone followers |
| Husky stuck on the median-strip berm (Cesium city map) | the berm high-centres it | no routes along it |
| "Another script is already driving the simulator" | a capture/survey/session still runs | wait for it; only one thing may drive at a time |
| `rae backup` refuses a file | image, array, > 5 MB, or in `datasets/`/`models/` | raw data stays local; undo the change (`git restore <file>`) or commit it deliberately by hand |
| `rae backup` does not include my new script or doc | new files are only added if they are capture record files | `git add <file>` once, then `rae backup "..."` |
| `matplotlib` crashes on import | system matplotlib vs NumPy 2 | use `rae figures` (runs `.venv-terrain`) |
| `pytest` crashes on ROS plugins | ROS pytest plugins | `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -m pytest -q ...` |
| An evaluation "worked" but numbers look odd | two evaluations shared one folder, or the constant beats every model | never reuse an eval folder (`rae eval` refuses); read `BOOTSTRAP.md` against the constant |
| Fab is missing | Fab exists only in the editor, not in `-game` | `rae sim stop`, then `rae unreal 54` |
| Killed an editor and lost level edits | killing discards unsaved work | save first; `rae` never stops editors |
| `pkill -f UnrealEditor` killed my terminal | `pkill -f` matches its own shell | never use it; `rae sim stop` stops by exact PID |

Still stuck: `rae status`, then the end of the Unreal log (`~/hercules_ws/launcher_logs/` for the
editor, `experiments/<stamp>_sim_start/unreal.log` for the standalone simulator), then the knowledge base.

## Offline Jackal patch/window study (2026-10-12)

From the repository root, using a fresh tag:

```bash
rae jackal-study prepare --tag 20261012_jackal_patch_repair_v1
rae jackal-study train --tag 20261012_jackal_patch_repair_v1
rae jackal-study report --tag 20261012_jackal_patch_repair_v1
```

Prepare freezes the protocol before labels and training; train requires matching options and uses
CUDA. Existing preparation/training destinations are refused. Inspect `DATA_CHECK.json` and
`paired_crops.jpg` before training. Default study: 0.5/1/1.5 m, three views, ResNet18/DINOv2/DINOv3,
Mz/Momega, three seeds, 60 epochs. Outputs: `datasets/<tag>/`, `results/<tag>/`, `models/<tag>/`.
This is an offline exploratory comparison; estimated calibration and sparse held-out terrain remain
limitations. It never connects to a physical robot.

If validation is still improving at the frozen-head epoch limit, preserve the original fits and
declare a validation-guided extension before inspecting test scores:

```bash
rae jackal-study extend --tag 20261012_jackal_patch_repair_v1 --head-epochs 600
rae jackal-study report --tag 20261012_jackal_patch_repair_v1 --use-head-extension --head-epochs 600
```

The extension uses new fit/checkpoint folders; it is an explicit protocol amendment. The recorded
12 Oct run used this extension. Do not rerun a completed tag as a fresh experiment.

Paper-style simulation and real Jackal plots: `rae paper-figures` writes PNG/PDF files to
`results/20261012_paper_style_figures/`; start with `figures.pdf`. It uses existing results and refuses
to replace a completed pack. Historical and corrected protocols are labeled separately.

## Browse the code

`rae structure` prints the first-party source inventory grouped by folder. `rae structure --write` refreshes `docs/audit/SOURCE_INDEX.md`; `rae structure --check` checks freshness. See `docs/STRUCTURE.md` for the directory guide. Neither command executes the inventoried source.

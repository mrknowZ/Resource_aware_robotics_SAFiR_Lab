# tools/ — the `rae` command

`tools/rae` is one command for the everyday tasks of this project: look at the simulator, open
Unreal, start and stop the standalone simulator, lift the drone, turn the Husky, survey, capture,
check a capture, build a dataset, evaluate, draw figures, rebuild indexes and the code graph, and back
up to git. **How to use it:** [`docs/USER_GUIDE.md`](../docs/USER_GUIDE.md). This file explains how it
is built.

| File | What it is |
|---|---|
| `rae` | the command (bash). `rae help` lists sub-commands; `rae <command> --help` explains one |
| `README.md` | this file |

## Install

`~/.local/bin` is on this machine's `PATH`, so a symlink makes `rae` work from any folder:

```bash
ln -s /home/holetown/resource_aware_exploration/tools/rae ~/.local/bin/rae   # done on 2026-09-25
rae help
```

On another machine without `~/.local/bin` on the `PATH`, either add
`export PATH="$HOME/.local/bin:$PATH"` to `~/.bashrc`, or call it by its full path
(`/home/holetown/resource_aware_exploration/tools/rae help`).

## How it works

- **It wraps, it does not re-implement.** Each sub-command runs an existing script in `scripts/`
  with the right interpreter and safe defaults. The only new code is five small helpers, each
  built from existing functions:

  | Helper | Built from | Used by |
  |---|---|---|
  | `scripts/sim_status.py` | getter RPC calls only (5 s timeout), `ps`, `ss`, Unreal crash folders | `rae status`, and the "is a simulation answering?" check of every motion command |
  | `scripts/drone_up.py` | `run_route_session.Rig.ensure_airborne` + `Rig.glide` | `rae drone up`, `rae survey` |
  | `scripts/husky_turn.py` | `run_route_session.Rig.rescue` | `rae husky turn` |
  | `scripts/check_capture.py` | `run_route_session.check_run`, `ue54_parity_probe.gyro_stats`, `ml.terrain_costs.labels.welch_psd` / `band_power` | `rae check`, and automatically after `rae capture` |

- **It prints the exact command before running it** (`[rae] in <repo>, running: ...`), so every
  step can be repeated by hand. It always runs from the repository folder; paths you type are taken
  relative to the folder you are in if they exist there, otherwise relative to the repository.
- **Interpreters** (checked by importing packages in each, 2026-09-25):

  | Variable in `rae` | Interpreter | Why |
  |---|---|---|
  | `HPY` | `/home/holetown/hercules_ws/herculesvenv/bin/python` | the only one with `msgpackrpc` (AirSim client); used for every simulator script and `check_capture.py` |
  | `MLPY` | `/home/holetown/ros2_env/bin/python3` (override: `RAE_ML_PYTHON=...`) | dataset, evaluation, bootstrap. It has numpy 2.2.6 + torch 2.10 + transformers; every `config.json` of the 2026-09-24 evaluations records numpy 2.2.6, and this is the only interpreter with both numpy 2.2.6 and torch/transformers (`.venv-terrain` and `/usr/bin/python3` have numpy 1.21.5; herculesvenv has numpy 2.2.6 but no torch). It is the `python3` a normal terminal gets (`~/.bashrc` activates `~/ros2_env`) |
  | `PLOTPY` | `.venv-terrain/bin/python` | figures: `matplotlib` fails to import under the other interpreters |
  | `GPY` | `/home/holetown/.local/share/graphify-venv/bin/python` | Graphify |
  | `SYSPY` | `/usr/bin/python3` | `index_records.py` (standard library only) |

## Safety rules built in

- **Simulator only.** Every helper talks to AirSim on `127.0.0.1:41451/41452`. Nothing talks to a physical
  robot. The only ROS 2 command is `rae rviz` (`ros2 launch terrain_geometry terrain.launch.py simulator:=true`):
  its adapter only reads LiDAR and pose from the simulator (no control), and its topics are `/terrain/*` and `/tf`.
  `rae rviz stop` and `rae sim stop` stop that launch by exact PID (SIGINT, then SIGTERM).
- **Motion only on the commands that say so:** `drone up`, `husky turn`, `survey`, `capture` (and
  `sim start`, which lands the vehicles). Before moving anything they check that a simulation is
  answering and that no other script is already driving it (only one thing may drive at a time).
- **`rae sim stop` stops only a standalone simulator**: the single `UnrealEditor` process whose
  arguments contain `-game`, found by exact PID with `ps -eo pid,args` and re-checked in
  `/proc/<pid>/cmdline` just before `kill`. It refuses if there is none or more than one, and it never
  stops an editor (an editor may hold unsaved work). No `pkill -f` / `pgrep -f` anywhere
  (`docs/knowledge_base/tooling.md`).
- **`rae backup`** stages only tracked changes and small record files, refuses images, arrays,
  anything over 5 MB and anything in `datasets/` or `models/` (except `.md` / `.gitkeep`), asks
  before committing, never adds AI attribution lines, and has `--dry-run`.

## Adding a sub-command

1. Put any new logic in a **new** script in `scripts/` built from existing functions; never edit an
   existing script from here.
2. Add `help_<name>` (a short text with one copy-paste example) and `cmd_<name>` to `rae`, and a line
   in `help_main` and in `main`'s `case`.
3. Use `run <interpreter> <script> ...` so the command is printed; validate numbers before anything
   moves; call `require_sim` and `require_idle` before motion.
4. Test: `bash -n tools/rae`, `rae <name> --help`, and the read-only paths for real.
5. Document it in `docs/USER_GUIDE.md`.

`rae structure [--write|--check]` calls the standard-library-only `scripts/maintenance/source_index.py`. It reads source without importing it; its generated output is `docs/audit/SOURCE_INDEX.md`.

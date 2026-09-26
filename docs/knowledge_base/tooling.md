# Tooling pitfalls (these recurred — check before running)

| Pitfall | Correct form |
|---|---|
| `pgrep -f` / `pkill -f "pattern"` matches **your own shell** and kills it (exit 144) — happened again 2026-09-24 | `ps -eo pid,comm \| awk '$2=="UnrealEditor"'`, then `kill <PID>` |
| `ps -eo … -p PID` — `-e` overrides `-p` | `ps -o … -p PID` |
| Counting processes with `grep` counts the grep/bash line itself | filter `!/awk/ && !/bash -c/` |
| `nohup setsid … &` reports "Done" at once; the launcher PID is not the python PID | find the python PID explicitly |
| Piped child output is block-buffered | `python -u` |
| `pytest` crashes on ROS plugins | `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -m pytest …` |
| Dashboard "Refresh Map" teleports the drone to 150 m and overwrites `simulation/hercules/forest/hercules_forest_orthomap_full.png` | don't press it during captures; restore with `git checkout -- <file>` |
| Telemetry dashboard polls in a tight loop (one UE thread at 100%) | don't run it during captures |
| A long `sleep` in a Bash call is blocked | background command with an `until` loop, or Monitor |
| `matplotlib` crashes on import under the terminal's default `python3` (`~/ros2_env`, NumPy 2.2.6; the system matplotlib was compiled against NumPy 1.x). `/usr/bin/python3` (NumPy 1.21.5) imports it fine (checked 2026-09-25) | plot with the project venv: `.venv-terrain/bin/python scripts/plot_round_results.py results/<dir>` |
| `git switch`/`checkout` in `~/hercules_ws/HERCULES` silently **overwrites git-ignored files** (e.g. `Blocks.uproject`) — broke the 5.2 project on 2026-09-24 | never switch branches in the simulator's checkout; use `git worktree add` for other branches |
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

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
| System `matplotlib` crashes on import (compiled against NumPy 1.x, system NumPy is 2.2.6) | plot with the project venv: `.venv-terrain/bin/python scripts/plot_round_results.py results/<dir>` |
| `git switch`/`checkout` in `~/hercules_ws/HERCULES` silently **overwrites git-ignored files** (e.g. `Blocks.uproject`) — broke the 5.2 project on 2026-09-24 | never switch branches in the simulator's checkout; use `git worktree add` for other branches |
| Shared y-axes in matplotlib: calling `invert_yaxis()` on every subplot flips the shared axis back and forth; blanking tick labels on one blanks them on all | don't share y for categorical rows; set `ylim` explicitly per panel |

### Opening Unreal (added 2026-09-24)
`scripts/unreal_launcher.sh` (app menu: **Unreal Launcher**, `~/.local/share/applications/unreal_launcher.desktop`) — menu for UE 5.4 / 5.2, our project or the project browser; refuses to open a project twice; warns if a simulator holds the RPC ports; logs to `~/hercules_ws/launcher_logs/`. CLI: `scripts/unreal_launcher.sh 54|54-browser|52|52-browser`.

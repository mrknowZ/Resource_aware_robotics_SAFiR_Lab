# scripts/hercules_diagnostics/ — Unreal-editor spawn diagnostics (2026-09-15)

Nine Unreal-editor Python scripts from the CityMap PlayerStart / underground-spawn investigation of
2026-09-15. They run **inside the Unreal editor** (`import unreal`), not from a normal terminal. All were
committed in `b632193` (2026-09-20).

Status: **one-off / legacy**. The spawn problem they investigated is now handled by
`scripts/start_cesium_sim.py` (slow-motion landing on streamed Cesium ground). Nothing in the current
pipeline calls them. The only reference is `scripts/clean_start_hercules.sh`, and it gives the wrong
paths (`scripts/create_player_start.py`, `scripts/monitor_spawn_agent.py`).

> **WARNING.** Five of these **change things**: they destroy and spawn PlayerStart actors, save the level
> or map, or overwrite `~/Documents/AirSim/settings.json` (which holds the 2026-09-24 clock fix). Do not
> run them on the current projects without a backup of `settings.json` and of the map.

## Contents

| File | What it does | Changes things? |
|---|---|---|
| `inspect_map.py` | Lists Cesium georeferences, tilesets and PlayerStarts of the open map | read-only |
| `inspect_hits.py` | Lists PlayerStarts and line-trace hits below them | read-only |
| `test_trace.py` | Line traces against the Cesium tileset | read-only |
| `check_both_maps.py` | **Loads** `/Game/CityMap` and `/Game/CityMapCalibrated` in turn and lists their PlayerStarts | loads maps (does not save) |
| `add_player_start.py` | Destroys all PlayerStarts, spawns one at (0, 0, 5635 cm), **saves `/Game/CityMapCalibrated`**, then **quits the editor** | **yes** |
| `create_player_start.py` | Destroys and spawns a PlayerStart (position from `HERCULES_SPAWN_X/Y/...` environment variables), **saves the level**, **writes `~/Documents/AirSim/settings.json`** | **yes** |
| `diagnose_and_set_spawn.py` | Traces the ground, compares it with the spawn Z in `settings.json`, then **writes `settings.json`** | **yes** |
| `step_by_step_solve.py` | Same idea step by step; **writes `settings.json`** | **yes** |
| `monitor_spawn_agent.py` | Traces the ground under the spawn and writes a JSON report | writes `log/hercules_spawn_monitor.json` (not present now) |

Interpreter: Unreal editor Python only.

## How to run (only if you really need to)

In the editor's Python console, or headless:

```text
py "/home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/inspect_map.py"
UnrealEditor <Blocks.uproject> -ExecutePythonScript="<file>"
```

Prefer the read-only ones. Back up `~/Documents/AirSim/settings.json` first; its tracked copy is
`simulation/hercules/uav_husky/config/pilot_leader_follower.json` (identical to the live file since
2026-09-25).

## Inputs and outputs

- Input: the map open in the editor; `~/Documents/AirSim/settings.json`.
- Output: printed text; for the writers, the level or map and `settings.json`; `log/hercules_spawn_monitor.json`.

## Related

- [`../README.md`](../README.md) — index of all scripts (legacy and hazard list).
- [`docs/knowledge_base/simulator.md`](../../docs/knowledge_base/simulator.md) — falling through the world, clock, settings.
- [`simulation/hercules/cesium/`](../../simulation/hercules/cesium/README.md) — the georeference calibration scripts from the same period.

# simulation/ — HERCULES simulator assets, settings and patches

This folder holds everything **this repository** keeps for the HERCULES simulator (Unreal Engine +
Cosys-AirSim): the AirSim settings template, the local C++ patch, Unreal-editor Python scripts that
built or calibrated maps, and the Jackal J100 vehicle asset. The simulator itself (engine and
HERCULES source) lives **outside** the repository, in `~/hercules_ws/`.

HERCULES is the only simulator for future work; Gazebo results are frozen evidence (decision D-012 in
[`docs/status/DECISIONS.md`](../docs/status/DECISIONS.md)). Simulated Husky results are not real Jackal results.

## Contents

| Path | What it is | Status |
|---|---|---|
| [`hercules/`](hercules/README.md) | All HERCULES material, one sub-folder per topic | see below |
| `hercules/uav_husky/` | AirSim settings template (`pilot_leader_follower.json`, identical to the live settings since 2026-09-25) and older templates | **current** (template) |
| `hercules/patches/` | `0001-hercules-local-simulator-fixes.patch`: the local C++ fixes, including the GFrameCounter kinematics guard | **critical; keep** |
| `hercules/validation_env/` | Custom-landscape and Cesium level tools (2026-09-23/24) | mixed |
| `hercules/cesium/` | CityMap georeference calibration and tile-collision tools (2026-09-17 to 09-19) | legacy |
| `hercules/forest/` | Procedural forest map builder and orthomaps (2026-09-22) | legacy |
| `hercules/jackal_j100/` | Jackal J100 glTF generator, Unreal import tools and plugin assets | dormant; tests pass |
| `hercules/assets_cc0/` | CC0 photoscanned ground textures (143 MB) | **git-ignored**, local only |
| `.gitkeep` | Leftover placeholder (A24) | — |

## The simulator outside this repository

| Path | What it is |
|---|---|
| `~/hercules_ws/HERCULES` | HERCULES checkout for **UE 5.2**, branch `main` (fork `github.com/mrknowZ/HERCULES`, remote `mine`). The standard simulator for all 2026-09-24 captures. **Never switch branches here**: `git switch` silently overwrites git-ignored project files such as `Blocks.uproject` (happened 2026-09-24; [`docs/knowledge_base/tooling.md`](../docs/knowledge_base/tooling.md)). |
| `~/hercules_ws/HERCULES54` | A `git worktree` of the same repository on branch **`ue54`**, for **UE 5.4**. It has the Fab plugin, which works on Linux in 5.4, and the Rural Australia environment (maps `RuralAustralia_Example_01..03`). Its `Blocks` project has its own copy of the JackalJ100 plugin, not a symlink. Port verified against 5.2 on 2026-09-24 (`results/20260924_ue54_verification/RESULTS.md`). |
| `~/hercules_ws/UE_5.4` | The Unreal engine (`Engine/Binaries/Linux/UnrealEditor`). UE 5.2 and its installer zip were removed on 2026-10-13 to free disk space; the `HERCULES` checkout is kept because `HERCULES54` is its worktree and its `ros2/` and `PythonClient/` are still used |
| `~/hercules_ws/herculesvenv` | Python venv with the AirSim client (`msgpackrpc`); run every simulator script with it |
| `~/Documents/AirSim/settings.json` | The **live** AirSim settings read at every Play or launch. Since 2026-09-25 (commit `45f8cc4`) it is byte-identical to `hercules/uav_husky/config/pilot_leader_follower.json`: `ScalableClock` at 1.0 and picture-in-picture sub-windows hidden. |

Both projects are `Unreal/Environments/Blocks/Blocks.uproject` in their checkout. Never open one project
in two editors, and never point the 5.4 project at files the 5.2 project uses
([`docs/knowledge_base/simulator.md`](../docs/knowledge_base/simulator.md), UE 5.4 section).

## How to open and run the simulator

Use the current tools, not the old launchers:

```bash
cd /home/holetown/resource_aware_exploration
tools/rae unreal 54                 # or scripts/unreal_launcher.sh 54 — open the 5.4 editor
tools/rae sim start --ue 52         # standalone simulator via scripts/start_cesium_sim.py
tools/rae status                    # read-only: what is running
```

See [`scripts/README.md`](../scripts/README.md) and [`docs/USER_GUIDE.md`](../docs/USER_GUIDE.md).

> **Do not use** `start_hercules.sh`, `start_forest_simulation.sh` (repository root),
> `scripts/run_uav_husky_simulation.sh` or `scripts/clean_start_hercules.sh`. They copy the template over the
> live settings (harmless since 2026-09-25 only because the two are now identical) and some kill every
> Unreal editor. Details: hazard list in [`scripts/README.md`](../scripts/README.md).
>
> **After any HERCULES rebuild** (for example `setup/build_hercules.sh`), check that the GFrameCounter
> kinematics guard is still there — [`hercules/patches/README.md`](hercules/patches/README.md).

## Related

- [`docs/knowledge_base/simulator.md`](../docs/knowledge_base/simulator.md) — every simulator problem and fix.
- [`docs/plans/UE54_UPGRADE_PLAN.md`](../docs/plans/UE54_UPGRADE_PLAN.md), [`docs/plans/CESIUM_SETUP_PLAN.md`](../docs/plans/CESIUM_SETUP_PLAN.md).
- [`docs/CODEBASE_MAP.md`](../docs/CODEBASE_MAP.md) — the capture pipeline that uses the simulator.

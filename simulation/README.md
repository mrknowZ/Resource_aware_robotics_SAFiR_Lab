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
| `~/hercules_ws/HERCULES54` | **The only simulator checkout** (UE 5.4). Since 2026-10-13 it is a standalone git repository (fork `github.com/mrknowZ/HERCULES`, remote `mine`) on branch `substep-energy` (= `ue54` + wheel-energy counters). It contains the Unreal project `Unreal/Environments/Blocks`, `PythonClient/` (used by every script) and the ROS bridge workspace `ros2/` (built 2026-10-13, 11 packages). Maps: Rural Australia (`/Game/RuralAustralia/Maps/RuralAustralia_Example_01..03`), Brushify (`/Game/Brushify/Maps/Forest/Woodland`, `Forest`, `Lake_Showcase`, added 2026-10-14) and `CityMapCalibrated` (Cesium). **Never `git switch` here while the project is in use**: it silently overwrites git-ignored files such as `Blocks.uproject` ([`docs/knowledge_base/tooling.md`](../docs/knowledge_base/tooling.md)). |
| `~/hercules_ws/UE_5.4` | The Unreal engine (`Engine/Binaries/Linux/UnrealEditor`), with the Fab plugin. UE 5.2, its zip and the old `~/hercules_ws/HERCULES` (5.2) checkout were removed on 2026-10-13 |
| `~/hercules_ws/herculesvenv` | Python venv with the AirSim client (`msgpackrpc`); run every simulator script with it |
| `~/Documents/AirSim/settings.json` | The **live** AirSim settings read at every Play or launch. Since 2026-09-25 (commit `45f8cc4`) it is byte-identical to `hercules/uav_husky/config/pilot_leader_follower.json`: `ScalableClock` at 1.0 and picture-in-picture sub-windows hidden. |

The project is `HERCULES54/Unreal/Environments/Blocks/Blocks.uproject`. Never open it in two editors at once.
Open the editor with `rae unreal 54`: it adds `r.Vulkan.KeepSwapChain=0`, without which a Fab download crashes the
editor on this NVIDIA driver ([`docs/knowledge_base/simulator.md`](../docs/knowledge_base/simulator.md), Brushify entry).
A map you add needs a PlayerStart and must not override the game mode (AirSim needs `AirSimGameMode`).

## How to open and run the simulator

Use the current tools, not the old launchers:

```bash
cd /home/holetown/resource_aware_exploration
tools/rae unreal 54                 # or scripts/unreal_launcher.sh 54 — open the 5.4 editor
tools/rae sim australia            # standalone simulator on Rural Australia + RViz
tools/rae sim start --map /Game/Brushify/Maps/Forest/Woodland   # any other map in the project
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

# simulation/hercules/cesium/ — CityMap Cesium calibration tools (2026-09-17 to 09-19)

Scripts from the period when the vehicles spawned **under** the Cesium photogrammetry ground on
`/Game/CityMap`. They calibrate the Cesium georeference height, tune tile streaming so collision exists
under the spawn point, fix tileset collision, and test that AirSim and the Cesium plugin run together.
The result of this work is the map `/Game/CityMapCalibrated`, which the 2026-09-24 captures used.

Status: **legacy**. The spawn problem is now handled at launch by `scripts/start_cesium_sim.py`
(slow-motion landing while Cesium streams). These scripts are cited in the 2026-09-17 to 09-21 handoffs.
Most of them **modify and save Unreal levels**; do not run them on the current projects without a reason
and a backup.

## Contents

| File | What it does | Changes things? | Run with |
|---|---|---|---|
| `sherbrooke_smoke_test.py` | Step-3 smoke test: Sherbrooke `CesiumGeoreference` + Google Photorealistic 3D Tiles in the Blocks project | saves `/Game/CesiumSmokeTests/SherbrookeSmoke` | Unreal editor, headless |
| `build_sherbrooke_coexist_map.py` | Step-4 map builder: same tiles, with the origin height corrected so the ground sits near Unreal Z = 0 | saves a level | Unreal editor |
| `calibrate_citymap_spawn.py` | One-shot correction of CityMap's georeference height from one ground trace | saves the map | Unreal editor |
| `calibrate_iterative.py` | Repeats the correction until the ground is at about Z = 0 at the spawn (one trace was not enough: the result depends on the tile LOD streamed at that moment) | saves the map | Unreal editor |
| `tune_tileset_streaming.py` | Sets tileset streaming properties so collision loads under the spawn before AirSim drops the vehicles | saves the level | Unreal editor |
| `reposition_viewport_over_spawn.py` | Moves the saved editor viewport over the spawn, because Cesium streams detail near the viewport, not near the vehicles | saves the level | Unreal editor |
| `check_and_fix_tileset_collision.py` | Diagnoses why the Husky LiDAR returned all-zero points on `/Game/CityMapCalibrated` and fixes the tileset collision property that is wrong | sets properties, saves | Unreal editor |
| `coexistence_probe.py` | Against a running Play session: do the Husky and drone still spawn and drive with the Cesium plugin active? **Drives the Husky** a short bounded distance at 0.3 m/s; saves one Husky and one drone camera snapshot | moves the Husky (simulation) | H (`herculesvenv`) |

"Unreal editor" = `py <file>` in the editor console, or headless
`UnrealEditor Blocks.uproject -run=pythonscript -script=<file>` (each file's docstring has its exact
command). H = `/home/holetown/hercules_ws/herculesvenv/bin/python`.

## Inputs and outputs

- Input: the open Blocks project and its Cesium maps. Written for the UE 5.2 project, which was removed on 2026-10-13;
  the UE 5.4 project (`~/hercules_ws/HERCULES54`) has its own Cesium 2.21.1 and `CityMapCalibrated`.
- Output: changed and saved Unreal levels inside that project (outside this repository); printed logs;
  `coexistence_probe.py` camera snapshots (location set by its arguments; unverified).

## Related

- [`docs/plans/CESIUM_SETUP_PLAN.md`](../../../docs/plans/CESIUM_SETUP_PLAN.md) — the step plan these belong to.
- [`docs/status/CESIUM_CAMERA_REGISTRATION_INVESTIGATION.md`](../../../docs/status/CESIUM_CAMERA_REGISTRATION_INVESTIGATION.md).
- [`docs/knowledge_base/simulator.md`](../../../docs/knowledge_base/simulator.md) — falling through the world, streaming while paused.
- [`scripts/hercules_diagnostics/`](../../../scripts/hercules_diagnostics/README.md) — PlayerStart scripts of the same period.
- [`../README.md`](../README.md)

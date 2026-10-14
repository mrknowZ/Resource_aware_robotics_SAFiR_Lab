# simulation/hercules/ — material for the HERCULES simulator

Files this project keeps for HERCULES (Unreal Engine + Cosys-AirSim). The simulator checkouts
checkout is outside the repository (`~/hercules_ws/HERCULES54`, UE 5.4; the UE 5.2 checkout was removed
2026-10-13); see [`../README.md`](../README.md) for how they fit together.

## Contents

| Folder | What it holds | Status | Run with |
|---|---|---|---|
| [`uav_husky/`](uav_husky/README.md) | AirSim `settings.json` template for the Husky + drone pair, older templates, one map-builder script | **current** (template) | — / Unreal editor |
| [`patches/`](patches/README.md) | Local C++ fixes to HERCULES as one patch (kinematics guard, skid-steer control, suspension, Cesium subsystem) | **critical; keep** | `git am` |
| [`validation_env/`](validation_env/README.md) | Heightmap baker for a landscape with measured roughness; Unreal level-preparation scripts; the one-tileset clean-up used before the Cesium 10-run test | mixed (2026-09-23/24) | any Python / Unreal editor |
| [`cesium/`](cesium/README.md) | CityMap Cesium georeference calibration, tile streaming and collision tools | legacy (2026-09-17 to 09-19) | Unreal editor (one script H) |
| [`forest/`](forest/README.md) | Procedural forest map builder, orthomaps, crops | legacy (2026-09-22) | Unreal editor |
| [`jackal_j100/`](jackal_j100/README.md) | Jackal J100 glTF generator and validator, Unreal import tools, plugin assets (linked into the 5.2 project) | dormant; tests pass | system python3 / Unreal editor |
| [`assets_cc0/`](assets_cc0/README.md) | CC0 photoscanned ground textures used by the heightmap baker | **git-ignored** (143 MB, local only) | — |

"Unreal editor" means the editor's Python: `py <file>` in its console, or headless
`UnrealEditor Blocks.uproject -run=pythonscript -script=<file>` / `-ExecutePythonScript=<file>`.
"H" is `/home/holetown/hercules_ws/herculesvenv/bin/python`.

## Which maps are current

- `/Game/CityMapCalibrated` (Cesium Google Photorealistic 3D Tiles, one tileset) — all 2026-09-24 route
  captures, launched by `scripts/start_cesium_sim.py`.
- `RuralAustralia_Example_01` / `_03` (UE 5.4 project only, from Fab) — first tests 2026-09-24
  (`results/20260924_ra01_test/`, `results/20260924_ra03_test/`).
- Older maps (`/Game/CityMap`, `HerculesForestMap`, the validation landscape, the J100 demo maps) are
  historical.

## Related

- [`../README.md`](../README.md) — the two HERCULES checkouts, engines and live settings.
- [`docs/knowledge_base/simulator.md`](../../docs/knowledge_base/simulator.md) — problems and fixes.
- [`scripts/README.md`](../../scripts/README.md) — the scripts that drive the simulator.

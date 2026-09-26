# simulation/hercules/validation_env/ — roughness validation landscape and Cesium level tools

Two groups of tools, both from 2026-09-23/24:

1. **A validation landscape with known roughness.** Every earlier environment gave the robot a smooth
   collision surface. `make_landscape_heightmap.py` bakes a 16-bit Unreal Landscape heightmap whose
   surface bands take their roughness from the displacement maps of CC0 photoscans (`../assets_cc0/`), so
   the look and the geometry of each band come from one source. The idea is a positive control: if the
   pipeline cannot find a relationship that was built in on purpose, the pipeline is at fault.
2. **Level clean-up for the Cesium tests** on `/Game/CityMapCalibrated`: remove the landscape again, and
   keep only the original Cesium tileset.

Result of the landscape test (2026-09-23, from [`docs/status/PROJECT_STATUS_2026-09-24.md`](../../../docs/status/PROJECT_STATUS_2026-09-24.md)):
the label was highly repeatable between runs (ρ 0.993) but followed terrain curvature, not the surface
textures — a null result for terrain awareness.

## Contents

| File | What it does | Changes things? | Status | Run with |
|---|---|---|---|---|
| `make_landscape_heightmap.py` | Bakes the heightmap PNG and a JSON manifest of zone boundaries. Options: `--out`, `--size`, `--quad-m`, `--zone-m`, `--detail-amp-m`, `--relief-amp-m`, `--separation`, `--detail-tile-m`, `--seed`. Its docstring gives the Unreal import steps (scale, `Collision Mip Level = 0`). | writes PNG + JSON here | one-off | any Python (numpy, Pillow) |
| `landscape_heightmap.json`, `landscape_fine.json`, `landscape_final.json` | Manifests of three bakes (size, quad size, height range, import scales, amplitudes, zone order) | — | tracked record | — |
| `landscape_*.png` | The baked heightmaps. **Git-ignored**; `make_landscape_heightmap.py` regenerates them | — | local only | — |
| `ground_truth.json` | In-band roughness per surface (mm) and the predicted order Grass < Ground < Gravel < Rock, at 0.87 m/s, 1–30 Hz. Which script wrote it is unverified. | — | tracked record | — |
| `prepare_landscape_level.py` | Prepares `/Game/CityMapCalibrated` so the imported landscape can carry a visual signal (terrain material) | **saves assets and the level** | one-off | Unreal editor, headless |
| `build_validation_track.py` | Builds a validation track of surface bands inside the editor | **saves assets and the level** | one-off | Unreal editor (`py <file>`) |
| `cesium_only_level.py` | Removes the landscape (which sat about 33 m under the Cesium ground) from `/Game/CityMapCalibrated` and restores the PlayerStart, raised 3 m | **destroys actors, saves the level** | used (KB `simulator.md`) | Unreal editor, headless |
| `keep_one_tileset.py` | Phase 0 of the Cesium 10-run plan: removes every tileset except `Cesium3DTileset_0` (logging each removed source first) | **destroys actors, saves the level** | used 2026-09-24 (the round-2 `session.json` records "Cesium3DTileset_0 only") | Unreal editor, headless |

"Unreal editor, headless" = `UnrealEditor Blocks.uproject -run=pythonscript -script=<file>`; the exact
command is at the top of each file.

## Inputs and outputs

- Input: `../assets_cc0/` (for the heightmap baker; git-ignored, must exist locally).
- Output: PNG and JSON in this folder; changed levels inside the HERCULES Blocks project (outside the repository).
- Captures on the landscape: `experiments/*landscape*` folders; analysis in `results/2026092[34]_*` (see
  `results/INDEX.md`).

## Related

- [`docs/plans/CESIUM_10RUN_TEST_PLAN.md`](../../../docs/plans/CESIUM_10RUN_TEST_PLAN.md) — Phase 0 uses `keep_one_tileset.py`.
- [`docs/knowledge_base/simulator.md`](../../../docs/knowledge_base/simulator.md) — "Landscape was 315 m away and 33 m below the Cesium ground".
- [`../assets_cc0/README.md`](../assets_cc0/README.md) · [`../README.md`](../README.md)

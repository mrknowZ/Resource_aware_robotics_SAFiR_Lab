# simulation/hercules/forest/ — procedural forest map (2026-09-22)

> Historical. The map was built in the UE 5.2 project, removed on 2026-10-13, so `HerculesForestMap` no longer
> exists on this machine. For a forest, use Brushify in the UE 5.4 project (`/Game/Brushify/Maps/Forest/`).

An attempt at an off-road forest environment built from engine primitives: `build_forest_map.py` creates
`/Game/Maps/HerculesForestMap` in the Blocks project with simple PBR materials, a 250 m × 250 m ground with
rolling hills, procedural trees, logs and rocks, lighting and a PlayerStart. The PNGs are aerial views of
that map.

Status: **legacy**. The forest ground is a smooth collision surface, so it carries no physical
roughness for the IMU to measure (the reason for the later `validation_env/` landscape; see its
heightmap baker's docstring). A LiDAR-driven capture on this map crashed the simulator (LiDAR segfault on
foliage, 2026-09-22; `simulation/hercules/patches/README.md`). Not used since.

## Contents

| File | What it is | Status |
|---|---|---|
| `build_forest_map.py` | Unreal-editor script that builds and saves `/Game/Maps/HerculesForestMap` (seed 20260922). Run headless by `scripts/build_forest_map.sh` (UE 5.2). | legacy |
| `test_mat.py` | Unreal-editor script that creates the forest material instances under `/Game/Materials/Forest`. No callers. | one-off |
| `hercules_forest_orthomap_full.png` | Aerial orthomap of the forest map. **Overwritten by the legacy `scripts/telemetry_dashboard.py` "Refresh Map" button** (which also teleports the drone); restore with `git checkout -- simulation/hercules/forest/hercules_forest_orthomap_full.png`. | tracked image |
| `hercules_forest_orthomap.png`, `center_crop.png`, `husky_crop.png` | Earlier orthomap and two crops (2026-09-22). No code references them (grepped). | tracked images |

## How to run (only to rebuild the historical map)

```bash
bash scripts/build_forest_map.sh        # headless UE 5.2 run of build_forest_map.py
```

The old launcher `start_forest_simulation.sh` (repository root) opens this map but first copies the
settings template over the live settings — see the hazard list in [`scripts/README.md`](../../../scripts/README.md).

## Inputs and outputs

- Output: the map and materials inside `~/hercules_ws/HERCULES/Unreal/Environments/Blocks/Content/`
  (outside this repository).
- A registration check was run on this map: `results/20260922_forest_env_check/` (image registration only,
  not a terrain-awareness result).

## Related

[`docs/guides/HERCULES_FOREST_SETUP.md`](../../../docs/guides/HERCULES_FOREST_SETUP.md) (historical guide) ·
[`../validation_env/README.md`](../validation_env/README.md) · [`../README.md`](../README.md)

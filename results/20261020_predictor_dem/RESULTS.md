# Predictor f with the height map added to the UAV input — results (SIMULATION, Lake_Showcase, 2026-10-20)

Protocol written before fitting: [PROTOCOL.md](PROTOCOL.md). Full table: [RESULTS_TABLE.md](RESULTS_TABLE.md); CIs in
`scores.json`; every held-out prediction in `predictions.csv`. Domain: simulated Husky, one Brushify map. Nothing here
is a Jackal or real-Husky result.

## What was added
Each segment now has two UAV inputs with the same footprint (4 m, travel direction up), both from the pre-drive 80 m
survey:
- the image patch (unchanged, `results/20261015_predictor/patches/`);
- **a height-map patch** (16 × 16 cells at 0.25 m) from the survey-depth DEM `results/20261015_explorer/world.npz`.

The height map is reduced to 4 features: grade along travel, |cross slope|, roughness and relief.
See [fig_image_plus_heightmap.png](fig_image_plus_heightmap.png).
- **Input check:** DEM grade vs measured segment grade gives r = 0.87, RMSE 1.6°, bias −0.08° (388 cruise segments,
  `dem_check.json`). All 515 segments lie inside the survey, so no rows were dropped (362 evaluated, as before).
- **Baselines** reproduce the 10-15 numbers exactly (for example, ResNet18 energy is 115 J).

## Result in plain words
| Output | Lane-out RMSE (speed / best image / **DEM**) | Verdict |
|---|---|---|
| Energy E (modelled) | 141 / 115 / **86 J** (−39 % vs speed; area-out 158 / 149 / **112 J**) | DEM passes both splits and beats every image model. Lane-out, the image adds nothing to the DEM. Area-out, ResNet18+DEM gives 100 J, which passes but is a single case. |
| Vibration Mz | 0.0170 / 0.0157 / **0.0160** (area-out 0.0175 / 0.0168 / **0.0164**) | DEM passes both splits. The image adds nothing to the DEM in either split, so the image's 10-15 Mz gain was mostly slope too. |
| Time T, dv | unchanged | speed remains best; the DEM adds nothing, as expected |
| Mω, tilt, d_min, area | small, mixed | DEM+speed passes for tilt area-out only (1.85 vs 1.94°). Image-adds-to-DEM passes in some cells only because DEM+speed overfits there: d_min area-out is 6.06 m vs 4.47 m for const. No model clearly beats const, so this is **no signal**. |

## Meaning
- The predictions written in the protocol held. The slope that the images read from shading is carried directly by
  the height map, with a lower error and without depending on the sun angle.
- Energy is **modelled** from slope and surface, so the DEM predicting it is a consistency check, not terrain evidence.
- The Mz gain (−6 to −7 %) is the one measured output the DEM improves. It is small, and this is one map.

## Limits
- One simulated map, one sun angle, two surfaces and straight lanes.
- The DEM comes from about 0.63 m depth pixels, so roughness below that scale is invisible.
- One area-out pass (ResNet18 adds to the DEM for energy) is not repeated lane-out. Treat it as unconfirmed.

## Next
- Use the height map plus speed as the predictor's terrain input; keep the image only where it adds to the DEM.
  That is nowhere confirmed on this map.
- A second map or lighting is needed before any general claim.

## Files (this folder)
`PROTOCOL.md`, `build_dem_inputs.py` → `dem_features.npz`/`.csv`, `dem_check.json`; `evaluate_dem.py` → `scores.json`,
`predictions.csv`, `RESULTS_TABLE.md`; `fig_inputs.py` → `fig_image_plus_heightmap.png`; `WORKLOG.md`.

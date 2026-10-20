# WORKLOG — height map added to the predictor's UAV input (2026-10-20, SIMULATION)

1. Read `results/20261015_predictor/` (build_inputs, evaluate, PROTOCOL, RESULTS) and KB `evaluation.md` (shading
   confound; validated survey DEM). Chose the validated `results/20261015_explorer/world.npz` elev as the height map.
2. Wrote `PROTOCOL.md` (inputs, models, gates, predictions) before any fit.
3. `build_dem_inputs.py`: 515 segments, 515 complete DEM patches, 0 NaN. Grade check r = 0.87, RMSE 1.6°, bias −0.08°
   (`dem_check.json`), so orientation and sign are right.
4. `evaluate_dem.py`: 362 rows, 0 dropped. Baselines equal the 10-15 numbers. Table in `RESULTS_TABLE.md`.
5. `fig_inputs.py` → `fig_image_plus_heightmap.png`; checked visually: L1/L2 uphill = bright patches.
6. `RESULTS.md` written; KB `evaluation.md` entry added.

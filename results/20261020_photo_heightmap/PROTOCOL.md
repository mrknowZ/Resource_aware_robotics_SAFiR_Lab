# Height map from the UAV photo alone vs from the UAV depth image — protocol (written 2026-10-20, BEFORE any estimate was run)

**Domain: SIMULATION** (Lake_Showcase, 80 m survey `experiments/20261014_lake_survey/{C,E,W}`). Nothing here is
real-drone evidence.

## Question
A real survey drone may carry only a colour camera. How well can a monocular depth network turn the survey photo alone
into the ground height map, compared with the height map from the simulator's depth image (the "true DEM")? What does
the loss cost the predictor?

## Two height maps, same grid and filter
- **True DEM (reference):** `results/20261015_explorer/build_world.py` → `world.npz` `elev`. It comes from DepthPlanar,
  with trees removed by grey opening (15 m window). It was validated against driven pose heights at RMSE 4–8 cm.
- **Photo DEM (estimate):** Depth Anything V2 (Hugging Face `depth-anything/Depth-Anything-V2-Large-hf`; the revision
  is recorded at run time). It runs on the GPU on `top_scene.png` (1280 px, 60° FOV) and outputs relative inverse
  depth, which is only known up to scale and offset.
  - The output is turned into height with an affine map, h = s·d + t (at 80 m, height relief is a few % of range, so
    an affine map in disparity is adequate).
  - It is then sampled onto the `world.npz` 0.25 m grid. Trees are removed by the same 15 m grey opening.
  - Each grid cell takes the photo whose centre is nearest, as in `build_world.py`.

## Scale and offset (s, t): two variants
- **A. Oracle:** s and t are fitted per photo by least squares against the true DEM on that photo's footprint. This is
  the best case for this network. It uses the reference, so it is an upper bound, not a usable method.
- **B. Transfer:** s and t are fitted on photo C only and applied unchanged to E and W. Within each photo, only the
  mean height is matched (the offset is irrelevant: every metric is relative). This tests whether one calibration flight
  transfers.

## Metrics (land cells, `cls` 1–2, of the C, E and W footprints)
- Height: RMSE after removing each photo's mean, and Pearson r, against the true DEM.
- Slope (2 m): mean absolute error in degrees, and r.
- Segment grade along travel (the same 4 m patch as `results/20261020_predictor_dem`) against the measured
  `out_grade_deg` (cruise segments). The reference figure is true DEM r = 0.87, RMSE 1.6°.
- Predictor: `results/20261020_predictor_dem/evaluate_dem.py` with the photo-DEM features in place of the true-DEM
  features, for modelled energy E and Mz, lane-out and area-out. The reference figures are true-DEM E 86 / 112 J and
  speed-only 141 / 158 J.

## Predictions (written now)
- **Oracle (A):** large slopes are recovered (slope r > 0.5); cm-scale height is not.
- **Transfer (B):** worse than A; the network's scale varies with scene content.
- **Predictor:** photo-DEM energy error lies between true DEM and speed-only.
- **Water:** the lake (no texture, reflections) is likely wrong. It is excluded from the land metrics, and its error is
  reported separately.

## Interpretation rules (fixed now)
- If the photo DEM's grade does not beat a flat-ground assumption against measured grade (r ≈ 0), report "no usable
  height from the photo".
- Energy stays **modelled**. One map and one sun angle: no claim beyond this simulator.

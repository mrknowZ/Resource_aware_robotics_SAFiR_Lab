# Predictor f with the height map added to the UAV input — protocol (written 2026-10-20, BEFORE any model was fitted)

**Domain: SIMULATION** (Lake_Showcase, simulated Husky). Follows `results/20261015_predictor/PROTOCOL.md`; only the
additions below are new. The 2026-10-15 study is left unchanged.

## Why
The 10-15 study found that the image models predict modelled energy by reading slope from shading (brightness vs
grade r = 0.74; `results/20261015_predictor/RESULTS.md`). Rule from the knowledge base (`evaluation.md`, "Survey-image
predictors read slope through shading"): give slope explicitly, from the survey depth, before crediting images.

## New input: the height-map patch
- **Source:** `results/20261015_explorer/world.npz` `elev` (0.25 m grid). It is built from the same pre-drive 80 m
  survey (DepthPlanar, trees removed by the grey-opening filter). It was validated against driven pose heights:
  RMSE 4–8 cm, corr 0.997 on sloped lanes (`world_validation.json`). The depth image is about 0.63 m per pixel, so
  the DEM is smooth at the patch scale.
- **Patch:** the same footprint as the image patch: 4 m × 4 m centred on the segment midpoint, travel direction up,
  16 × 16 cells (0.25 m), bilinear. Heights are relative to the patch mean.
- **Features (4):**
  - grade along travel, degrees, signed (+ = uphill), from a least-squares plane;
  - cross slope, degrees, absolute value, from the same plane;
  - roughness: RMS of the plane residual, m;
  - relief: max − min, m.
- A segment whose patch has any NaN cell (outside the survey) is dropped from every model, and the count is reported.
  No gap filling.
- **Sanity check (not an input):** the DEM grade is compared with the measured `out_grade_deg` of the same segment.

## Models (added to the 10-15 list; same rows, splits, α grid, bootstrap)
5. **dem+speed:** ridge on [DEM4, v_ref, v_ref²]. The inputs are standardised on the training fold.
6. **dinov2+dem+speed** and **resnet18+dem+speed:** ridge on [PCA16(image features), DEM4, v_ref, v_ref²].

## Gates
- **PASS dem+speed:** the CI of RMSE(dem+speed) − RMSE(speed) lies entirely below 0.
- **PASS image adds to DEM:** the CI of RMSE(image+dem+speed) − RMSE(dem+speed) lies entirely below 0.

## Predictions (written now)
- **E_model:** dem+speed beats speed, and matches or beats image+speed. Grade drives modelled energy (r = 0.91).
- **Image adds to DEM:** for E_model it should fail if the 10-15 image gain was slope through shading.
- **Mz:** if the image's small Mz gain was also slope, image+dem+speed will not pass against dem+speed.
- **T, dv, Mω, tilt, d_min, area:** no change expected.

## Interpretation rules (fixed now)
- E_model stays **modelled** (from our surface map and Crr table). A DEM model that predicts it is reading the same
  slope the model uses. That is a consistency check, not terrain evidence.
- If const ≈ best model, report "no signal".
- The scope is one map, one sun angle and two surfaces, with no claim beyond this simulator.

# 20260922_forest_env_check — registration check on the UE forest map

**Date:** 2026-09-22 · **Status: verification of image registration only.** Not a terrain-awareness result.
There is no write-up in this folder; the numbers below are read from `measurement_forest_nadir.json`, and the
measurement is cited in `docs/status/PROBLEM_SOLUTION_LOG.md` (section A1) as proof of the per-vehicle frame fix.

## What was run

`scripts/check_homography_alignment.py` with tag `forest_nadir`, on the UE-native forest map
(`/Game/Maps/HerculesForestMap`, per `start_forest_simulation.sh`; the map name is not recorded in the JSON, so
this link is unverified). The drone hovered over the Husky (commanded lead 0 m, 10 m AGL); the Husky's known
position was projected into the nadir image with the old (per-vehicle frames mixed) and the corrected
convention, and compared with where the Husky was detected.

## Headline numbers (from `measurement_forest_nadir.json`)

| Convention | Error (m) | Error (px) |
|---|---|---|
| old pipeline | 2.957 | 365.9 |
| corrected | 0.271 | 30.1 |

Drone height used: 8.96 m (pipeline) vs 9.96 m (corrected). The commit that added the forest map (`5cbf72f`)
also reports that forest ground texture measured ~109× the Cesium Laplacian variance at 10 m AGL, and warns that
the ground's *collision* roughness was not yet established on this map.

## Contents

| File | What it is |
|---|---|
| `frame_forest_nadir.png` | the nadir frame |
| `annotated_forest_nadir.png` | the frame with predicted (both conventions) and detected Husky positions |
| `measurement_forest_nadir.json` | poses, predicted and detected pixels, errors, station accuracy |

All files tracked in git. Related: `../20260921_homography_alignment_check/` (the same check on Cesium),
`../forest_verification/`.

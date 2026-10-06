# One discovered-area definition for the next trajectory test (2026-10-06)

Simulation only, offline (no simulator, no GPU). Problem: `docs/knowledge_base/evaluation.md`, "Discovered-area label
and predictor measured different regions (2026-10-06)"; `results/20261006_trajectory_test/WORKLOG.md` (22:00).
**The pre-registered verdict of results/20261006_trajectory_test stays FAIL (area 2/10). Nothing here changes it.**

## What changed
`scripts/trajectory_test.py` (defaults unchanged):
- `run --area-label known --area-known-json <validation.json>`: the geometric area score compares the prediction with
  the measured area **inside the drone survey height map** (`measured.area_known_m2` of
  `geometric_predictors.py validate --every 1`), not the label's all-cell area. Refuses a validate output that is not
  every scan (the label uses every scan). Rows keep the all-cell areas for reference; `scores.json` records
  `area_label`, the source and a note that this was not the definition pre-registered for the 6 Oct test.
- `reach-plans --refs refs.json --drives drives.csv --out DIR` — **DIAGNOSTIC, uses post-drive information**: each
  non-completed reference is cut at the arc length reached (last logged pose projected on the reference); output files
  carry `post_drive_information`. Run `geometric_predictors.py plans` on them; `run` refuses such plans unless
  `--allow-post-drive-geometry`, and then marks the score `post_drive_diagnostic: true`. Never a pre-drive prediction.
- Geometric scoring moved into `geometry_scores()` (testable); tests `scripts/tests/test_trajectory_test_area.py` (5 pass;
  with `test_trajectory_outcomes.py` and `ml/costmap/test_multiobjective.py`: 45 passed).

## Reproduction check (default behaviour)
All three committed scorings re-run into the scratch folder with the modified script are **byte-identical**
(`cmp`; sha256 of scores.json `f4f3948d…`): `score_primary/` (scores.json + predictions.csv),
`score_primary_excl_lane01/`, `score_secondary/` (test segments from
`results/20261006_trajectory_captures_prep/labels_existing/segments.csv`). No file under results/20261006_trajectory_test changed.

## Post-hoc diagnostics on the 6 Oct drives (NOT a verdict)
| output | area within ±10 % | notes |
|---|---|---|
| committed (label, all cells) | 2/10 | pre-registered, FAIL |
| `score_known_refpath/` (known region, every scan, full reference) | 8/10 | lane_03 +40.9 % (stalled at 13 of 31 m); obst_02 −10.3 % |
| `score_known_reach_DIAGNOSTIC/` (known + reference cut at reach) | 7/10 | stalled drives now −14.6 % (lane_03), −11.7 % (lane_04), −9.8 % (curve_03) |

Caution: with the known region, all 7 completed drives are under-predicted (−6.6 … −10.3 %, mean ≈ −8 %), so the
±10 % tolerance is close to the bias; every-scan measurements are 2.6–4.7 % larger than the every-2nd-scan ones the
tolerance was set on. Cutting stalled paths removes the over-prediction but the robot keeps scanning
(and tilting) while stuck, so they become under-predicted. d_min: 9/10 in all three (obst_02 −1.88 m).
Inputs: `reach_plans/`, `geometry_reach_seed1/` (`.venv-terrain`, held-out frames of `geometry_seed1/plans.json`).

## Proposals (not done)
- `geometric_predictors.py plans` does not intersect predicted cells with `known_area_cells` (validate does); add a
  `--restrict-known` flag so prediction and label use literally the same cell set.
- `trajectory_outcomes.py` could write `area_known_m2` per window given survey frames, removing the validate step.

## Proposed pre-registration text for the next area test
> **Discovered area A.** Measured A = number of 0.5 m cells hit by a LiDAR return within R = 15 m over every scan of
> the drive, counting only cells whose centre lies on a known cell of the drone survey height map used for the
> prediction (`geometric_predictors.py validate --every 1`, `measured.area_known_m2`; scored with
> `trajectory_test.py run --area-label known --area-known-json …`). Predicted A = ray-cast of the simulated LiDAR along
> the full reference path (pose spacing 0.35 m, attitude `ground`) on the same height map, before any drive.
> **Pass:** |predicted − measured| / measured ≤ 10 % on ≥ 8 of 10 drives. Coverage: the survey must cover R = 15 m
> around every route (checked before driving: fraction of the 15 m buffer on known cells, reported per route); if it
> does not, the known-region label above is the only valid one. Stalled drives stay in the test and are scored against
> the full-path prediction; the reach-cut prediction (`reach-plans`) is reported only as a labelled post-drive
> diagnostic. The known 6 Oct bias (≈ −8 % on completed drives) is stated here before any new drive.

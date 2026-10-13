# Jackal endpoint and paired patch study — 2026-10-12

## What happened / cause
The raw-image extension centred an IMU interval on the distance-midpoint timestamp, although its
duration came from endpoint timestamps. Under nonconstant speed this shifts the interval. The
trajectory-label builder had the complementary issue: it attached image position to the time
midpoint instead of the spatial midpoint. Changing one timestamp without changing image readers
would propagate inconsistent patch identity.

## How found and fixed
The paper audit traced both code paths. `ml/terrain_costs/windows.py` now provides explicit interval
slicing with gap/coverage checks. Raw-image output defaults to a new `_endpoint_v2` destination.
Trajectory labels carry `spatial_center_t` and `imu_center_t`; drone cutters and dataset builders
read the spatial timestamp using `scripts/field/label_times.py`, with legacy fallback.
No historical image or sensor file was overwritten.

The read-only GPU diagnostic reproduced historical real labels to their 5-decimal rounding tolerance
and measured the corrected interval on 523 steady points. Mz RMS change: 0.002082 R1, 0.001990 R2;
maximum timing shifts 50.458 ms and 11.813 ms. This confirms a small real implementation error,
not a demonstrated explanation for failed terrain prediction.

## New paired experiment
`rae jackal-study prepare|train|extend|report` builds 0.5/1/1.5 m crops at the same locations,
with exact odometric traversal intervals and GPU labels/projections. Arms: UAV, front BEV and
masked perspective crop of the same front-frame ground polygon. Source frame identities and
2 m block-edge buffers prevent direct split overlap. Original source centres are preserved so
subcropping existing UAV images does not pretend to add new full-resolution information.

214 of 885 source locations survive shared checks: 122 train, 39 validation, 14 same-area test,
39 R2 test. Labels have nonzero variance. This exposes limited data rather than resolving it:
training has no grass and R2 is grass-only; validation lacks gravel. The same-area test contains
three spatial groups. Front calibration remains estimated, and a robot-tracking residual ≤10 cm
is not independent proof of ground-patch registration ≤10 cm.

162 initial GPU fits (three backbones, three scales, three views, two targets, three seeds) completed.
All DINO heads were still improving on validation at epoch 60. A separately preserved 600-epoch
head extension was specified before inspecting model test scores. The historical short-budget
results remain available. Do not describe unequal training schedules as a pure backbone ablation.

## Evidence and rules
Output folder: `results/20261012_jackal_patch_repair_v1/` (`PROTOCOL.json`, `DATA_CHECK.json`,
`window_sensitivity/RESULTS.md`, `VALIDATION.md`, training histories and final `RESULTS.md`).
Data: `datasets/20261012_jackal_patch_repair_v1/`; weights: `models/20261012_jackal_patch_repair_v1/`.
Tests explicitly use fixture signals, distinct from the measured research data.

Do not improve the apparent result by relaxing alignment/motion gates after seeing test scores.
Shorter spatial targets change spectral support; compare each to its own baselines. Missing
terrain classes, independent calibration and physical route trials remain collection gates.

## Held-out findings (completed)
All 270 fits finished. At 1.5 m, ResNet Mz front BEV/perspective RMSE is 0.3497/0.3521
on the 14-point spatial test and 0.1719/0.1716 on grass-only R2. Paired intervals include zero.
There is no consistent BEV benefit or proven optimal patch size. All configurations beat the training
constant on the small spatial test, but this does not certify generalization. Validation-selected R2
predictors show weak/negative within-grass correlation and compressed variation: for 1.5 m ResNet
Momega, prediction std 0.001 versus label std 0.0382. Improved mean offsets can beat the constant
without useful local terrain prediction. Found by inspecting predictions, not merely training exit codes.

The appropriate remedy is independently checked geometry, balanced repeated terrain/speed coverage
and a new-site holdout; it has not been performed. Do not call these models field-ready. The study
also remains budget-limited: 25/108 extended heads and 29/54 ResNet fits choose their final epoch.
Evidence: ASSESSMENT.md, validation_selected.json, fit_predictions.json and results.json in the
output folder above. No further training choices were made from test scores.

# Assessment: implemented and trained, generalization remains unverified

**Result:** endpoint/image-centre repair and paired scale/BEV evaluation completed on real recorded Jackal data. This is an offline exploratory result, not a completed paper reproduction or a field-navigation validation. No new simulation experiment was run.

## What changed and why

- Raw-image labels now use explicit traversal endpoints. Image location uses the spatial midpoint, with a separate IMU time midpoint. Historical data remain unchanged.
- The old interval shift was real but small: Mz RMS changes 0.002082 (R1) / 0.001990 (R2) over 523 steady points. This does not establish that timing caused previous weak prediction.
- Compared 0.5, 1.0 and 1.5 m patches at identical locations: UAV, front BEV and masked front perspective from the same ground polygon. Front images are 2–5 m away; nominal source centre spacing is 0.3 m.
- 214 of 885 points survived common checks: train 122, validation 39, spatial test 14 (3 groups), nearby same-day R2 test 39 (6 groups). No grass in training; R2 test is entirely grass. Validation lacks gravel.
- Ran 162 initial fits plus 108 separately preserved DINO-head extensions on CUDA. ResNet18: 60 epochs, fully fine-tuned; DINOv2/v3: frozen features, 600-epoch heads. Three seeds, validation-selected checkpoints. Training budgets and adaptation differ, so this is not a pure backbone comparison.
- Extension was decided from validation histories before test-score inspection. 25/108 extended heads and 29/54 ResNet fits still select their final epoch; convergence is not established. No further tuning after seeing these test scores.

## BEV versus no BEV

ResNet18, 1.5 m, vibration Mz; lower RMSE is better. Three-seed prediction ensemble:

| Holdout | UAV | Front BEV | Front perspective | Constant |
|---|---:|---:|---:|---:|
| spatial_test | 0.3647 | 0.3497 | 0.3521 | 0.4587 |
| external_test | 0.1631 | 0.1719 | 0.1716 | 0.1674 |

BEV minus perspective RMSE is −0.00235 on the spatial test (descriptive cluster interval [−0.13084, +0.00486]) and +0.00029 on R2 ([−0.00104, +0.00059]). Both include zero. Results across backbones, targets and scales are mixed; there is no general BEV benefit demonstrated here.

## Configurations chosen by validation, not by test ranking

For each scale/target, the table selects the model/view with the lowest mean validation RMSE across seeds. This is a descriptive summary of the fixed grid. It does not select a winning scale from test results; changing scale changes the label itself.

| Patch m | Target | Validation choice | Spatial gain over constant | R2 gain over constant | R2 prediction/label std | R2 correlation |
|---:|---|---|---:|---:|---:|---:|
| 0.5 | Mz | dinov3 / front_perspective | 26.2% | -23.0% | 0.0701 / 0.1841 | 0.073 |
| 0.5 | Momega | dinov3 / front_perspective | 19.3% | 8.2% | 0.0078 / 0.0525 | -0.190 |
| 1 | Mz | dinov3 / front_perspective | 23.3% | -23.4% | 0.0477 / 0.1733 | -0.023 |
| 1 | Momega | dinov3 / front_perspective | 27.3% | 16.8% | 0.0071 / 0.0420 | -0.302 |
| 1.5 | Mz | resnet18 / front_bev | 23.8% | -2.7% | 0.0068 / 0.1553 | 0.055 |
| 1.5 | Momega | resnet18 / front_perspective | 35.2% | 7.8% | 0.0010 / 0.0382 | 0.185 |

Positive gain means lower RMSE than the training-mean constant. All 54 configurations beat that constant on the small spatial test; 51 beat the surface-average baseline. On R2, 37/54 beat the constant, but the validation-selected models show weak or negative within-grass correlation and compressed prediction variation. In particular, 1.5 m ResNet angular-motion prediction std is about 0.001 against label std 0.0382. Baseline gains can reflect an improved average offset; they are not sufficient evidence of local terrain awareness. R2 surface baseline falls back to the training mean because grass is absent from training.

## What remains unresolved

- No validated optimal patch size: 0.5 m is a candidate, not proven better for Jackal. Its median window is 0.93 s, less than one 1 Hz cycle; 1/1.5 m medians are 1.86/2.79 s. Native 50 Hz IMU supports the declared 1–20 Hz adaptation, not the paper’s full 1–30 Hz band.
- Estimated camera mounting and robot-tracking residuals do not independently verify 10 cm ground registration. Small UAV crops inherit a 128 px parent; this is not new aerial detail.
- Three spatial test groups are too few for strong uncertainty claims; R2 is one nearby same-day recording. Bootstrap intervals are conditional on these groups, average model seeds, and are not adjusted for multiple comparisons. Historically studied recordings are not newly unseen research evidence.
- New independent calibration, balanced repeated terrain/speed collection and genuinely independent sites are needed. Freeze the next evaluation protocol before new measurements. Do not relax gates or choose a model because its test score looks best.
- Figure 3 range study, controlled blur, local-plane/depth extension, energy work, simulation support correction and physical route trials are separate remaining plan items. No autonomous driving was performed.

## Evidence / output folders

- Evaluation: `results/20261012_jackal_patch_repair_v1/`; full values in RESULTS.md/results.json, selection diagnostics in validation_selected.json, compact preserved predictions in fit_predictions.json.
- Dataset: `datasets/20261012_jackal_patch_repair_v1/`; checkpoints: `models/20261012_jackal_patch_repair_v1/`.
- Implementation checks: VALIDATION.md (49, 62 and 17 passing checks in separate, partially overlapping suites). Graph freshness is checked separately; it is not model validation.
- Next gate: independently validate ground registration and collect balanced repeated terrain at a new site before claiming transferable terrain prediction.

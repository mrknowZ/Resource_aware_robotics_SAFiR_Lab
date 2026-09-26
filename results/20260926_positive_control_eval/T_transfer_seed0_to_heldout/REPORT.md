# Report: T_transfer_seed0_to_heldout (135 samples, dataset 20260926_positive_control_transfer_wingates_clean)

Cluster bootstrap by run, 5000 resamples; model predictions averaged over seeds; oracle = training-run mean Mz of the sample's surface; position = training mean Mz within 1.0 m northing (no image, no surface label).

| Model | RMSE | RMSE − const [95% CI] | MAE − const [95% CI] |
|---|---|---|---|
| oracle | 0.3266 | -0.2061 [-0.3305, -0.0871] | -0.1723 [-0.2493, -0.1111] |
| position | 0.9637 | +0.4311 [+0.2951, +0.5783] | +0.4186 [+0.3300, +0.5148] |
| resnet18 | 0.3720 | -0.1607 [-0.2394, -0.0593] | -0.1372 [-0.2099, -0.0575] |
| dinov2 | 0.3458 | -0.1869 [-0.2688, -0.0795] | -0.1484 [-0.2170, -0.0800] |
| dinov3 | 0.3339 | -0.1988 [-0.2776, -0.1016] | -0.1469 [-0.2125, -0.0829] |
| colour ridge | 0.5899 | +0.0572 [-0.0709, +0.1823] | +0.0755 [-0.0478, +0.1990] |
| constant | 0.5327 | — | — |

## Paired model differences: RMSE(m1) − RMSE(m2) [95% CI] (same cluster resamples)

| m1 − m2 | ΔRMSE [95% CI] |
|---|---|
| resnet18 − dinov2 | +0.0262 [+0.0062, +0.0503] |
| resnet18 − dinov3 | +0.0381 [+0.0125, +0.0632] |
| dinov2 − dinov3 | +0.0119 [-0.0191, +0.0354] |
| resnet18 − oracle | +0.0454 [-0.0175, +0.1082] |
| dinov2 − oracle | +0.0192 [-0.0454, +0.0839] |
| dinov3 − oracle | +0.0073 [-0.0583, +0.0694] |

## Per fold: Spearman ρ (RMSE)

| fold | n | oracle | position | resnet18 | dinov2 | dinov3 | colour ridge | const RMSE |
|---|---|---|---|---|---|---|---|---|
| fold_0_seed0_to_heldout | 135 | +0.76 (0.327) | -0.48 (0.964) | +0.75 (0.372) | +0.81 (0.346) | +0.81 (0.334) | +0.58 (0.590) | 0.533 |

## Per surface: RMSE − constant [95% CI]; mean prediction vs mean target; within-surface ρ

| surface | n | mean Mz | oracle | position | resnet18 | dinov2 | dinov3 | colour ridge |
|---|---|---|---|---|---|---|---|---|
| smooth | 22 | 0.005 | -0.490 [-0.490, -0.489]; pred 0.016; ρ +nan | +1.154 [+1.110, +1.173]; pred 1.653; ρ +0.08 | -0.387 [-0.445, -0.338]; pred 0.083; ρ +0.25 | -0.361 [-0.393, -0.335]; pred 0.138; ρ +0.63 | -0.287 [-0.326, -0.261]; pred 0.212; ρ +0.65 | +0.115 [-0.049, +0.282]; pred -0.499; ρ +0.46 |
| fine_gravel | 40 | 0.719 | -0.087 [-0.142, -0.008]; pred 0.684; ρ +nan | +0.432 [+0.397, +0.465]; pred 0.019; ρ -0.05 | +0.034 [-0.133, +0.198]; pred 0.930; ρ +0.17 | +0.015 [-0.064, +0.083]; pred 0.626; ρ +0.05 | -0.007 [-0.050, +0.048]; pred 0.673; ρ +0.03 | +0.326 [+0.075, +0.537]; pred 1.231; ρ +0.02 |
| coarse_rock | 21 | 1.423 | -0.510 [-0.869, -0.071]; pred 1.651; ρ +nan | -0.145 [-0.160, -0.131]; pred 0.667; ρ +0.14 | -0.421 [-0.536, -0.229]; pred 1.078; ρ -0.07 | -0.481 [-0.731, -0.095]; pred 1.388; ρ -0.24 | -0.476 [-0.668, -0.124]; pred 1.301; ρ -0.06 | -0.327 [-0.468, -0.254]; pred 0.939; ρ +0.06 |
| boundary | 52 | 0.466 | -0.002 [-0.006, +0.001]; pred 0.484; ρ +nan | +0.358 [+0.299, +0.423]; pred 0.498; ρ -0.60 | -0.021 [-0.075, +0.034]; pred 0.558; ρ +0.51 | -0.042 [-0.120, +0.037]; pred 0.461; ρ +0.61 | -0.083 [-0.121, -0.037]; pred 0.499; ρ +0.66 | +0.127 [+0.039, +0.209]; pred 0.588; ρ +0.35 |

## Registration subset: source-frame fiducial error <= 1.0 m (114 of 135 samples)

| Model | RMSE − const [95% CI] | MAE − const [95% CI] |
|---|---|---|
| oracle | -0.2159 [-0.3368, -0.0925] | -0.1863 [-0.2659, -0.1147] |
| position | +0.4378 [+0.3087, +0.5893] | +0.4312 [+0.3372, +0.5409] |
| resnet18 | -0.1776 [-0.2575, -0.0787] | -0.1541 [-0.2409, -0.0693] |
| dinov2 | -0.2039 [-0.2992, -0.0799] | -0.1668 [-0.2516, -0.0865] |
| dinov3 | -0.2131 [-0.2924, -0.1105] | -0.1633 [-0.2363, -0.0927] |
| colour ridge | +0.0340 [-0.0859, +0.1593] | +0.0494 [-0.0690, +0.1745] |

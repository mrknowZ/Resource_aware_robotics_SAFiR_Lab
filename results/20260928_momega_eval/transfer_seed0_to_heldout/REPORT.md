# Report: transfer_seed0_to_heldout (135 samples, dataset 20260926_positive_control_transfer_wingates_clean)

Cluster bootstrap by run, 5000 resamples; model predictions averaged over seeds; oracle = training-run mean Momega of the sample's surface; position = training mean Momega within 1.0 m northing (no image, no surface label).

| Model | RMSE | RMSE − const [95% CI] | MAE − const [95% CI] |
|---|---|---|---|
| oracle | 0.0644 | -0.0441 [-0.0685, -0.0158] | -0.0301 [-0.0465, -0.0152] |
| position | 0.1736 | +0.0650 [+0.0419, +0.0923] | +0.0697 [+0.0541, +0.0868] |
| resnet18 | 0.0741 | -0.0344 [-0.0471, -0.0174] | -0.0253 [-0.0385, -0.0105] |
| dinov2 | 0.0726 | -0.0360 [-0.0531, -0.0129] | -0.0235 [-0.0347, -0.0114] |
| dinov3 | 0.0715 | -0.0370 [-0.0524, -0.0166] | -0.0239 [-0.0351, -0.0128] |
| colour ridge | 0.1035 | -0.0050 [-0.0230, +0.0150] | +0.0075 [-0.0119, +0.0249] |
| constant | 0.1085 | — | — |

## Paired model differences: RMSE(m1) − RMSE(m2) [95% CI] (same cluster resamples)

| m1 − m2 | ΔRMSE [95% CI] |
|---|---|
| resnet18 − dinov2 | +0.0016 [-0.0064, +0.0077] |
| resnet18 − dinov3 | +0.0026 [-0.0039, +0.0087] |
| dinov2 − dinov3 | +0.0011 [-0.0030, +0.0054] |
| resnet18 − oracle | +0.0097 [-0.0075, +0.0231] |
| dinov2 − oracle | +0.0082 [-0.0035, +0.0183] |
| dinov3 − oracle | +0.0071 [-0.0065, +0.0178] |

## Per fold: Spearman ρ (RMSE)

| fold | n | oracle | position | resnet18 | dinov2 | dinov3 | colour ridge | const RMSE |
|---|---|---|---|---|---|---|---|---|
| fold_0_seed0_to_heldout | 135 | +0.78 (0.064) | -0.47 (0.174) | +0.76 (0.074) | +0.77 (0.073) | +0.78 (0.072) | +0.60 (0.104) | 0.109 |

## Per surface: RMSE − constant [95% CI]; mean prediction vs mean target; within-surface ρ

| surface | n | mean Momega | oracle | position | resnet18 | dinov2 | dinov3 | colour ridge |
|---|---|---|---|---|---|---|---|---|
| smooth | 22 | 0.040 | -0.077 [-0.078, -0.077]; pred 0.054; ρ +nan | +0.201 [+0.190, +0.206]; pred 0.331; ρ +0.24 | -0.065 [-0.075, -0.055]; pred 0.061; ρ -0.22 | -0.061 [-0.068, -0.054]; pred 0.069; ρ +0.10 | -0.048 [-0.055, -0.043]; pred 0.083; ρ -0.01 | +0.006 [-0.023, +0.035]; pred -0.036; ρ -0.16 |
| fine_gravel | 40 | 0.169 | -0.015 [-0.024, -0.001]; pred 0.162; ρ +nan | +0.068 [+0.064, +0.073]; pred 0.054; ρ -0.18 | -0.004 [-0.032, +0.029]; pred 0.197; ρ +0.40 | -0.000 [-0.014, +0.016]; pred 0.162; ρ +0.17 | -0.001 [-0.009, +0.013]; pred 0.161; ρ +0.03 | +0.043 [+0.004, +0.081]; pred 0.250; ρ +0.25 |
| coarse_rock | 21 | 0.327 | -0.111 [-0.176, -0.012]; pred 0.332; ρ +nan | -0.024 [-0.029, -0.018]; pred 0.158; ρ +0.28 | -0.080 [-0.104, -0.039]; pred 0.236; ρ +0.10 | -0.092 [-0.138, -0.017]; pred 0.282; ρ -0.18 | -0.089 [-0.126, -0.024]; pred 0.266; ρ +0.01 | -0.066 [-0.092, -0.045]; pred 0.210; ρ +0.18 |
| boundary | 52 | 0.130 | +0.000 [-0.002, +0.002]; pred 0.123; ρ +nan | +0.055 [+0.046, +0.065]; pred 0.125; ρ -0.65 | -0.006 [-0.016, +0.002]; pred 0.137; ρ +0.46 | -0.002 [-0.011, +0.006]; pred 0.121; ρ +0.53 | -0.011 [-0.017, -0.007]; pred 0.128; ρ +0.66 | +0.016 [-0.003, +0.036]; pred 0.144; ρ +0.36 |

# Gate report — Momega (824 REAL patches, 27 blocks)

Label mean 0.114, sd 0.055. Cluster bootstrap by block, 5000 resamples, paired.

| predictor | RMSE | Spearman |
|---|---|---|
| resnet18 | 0.0296 | 0.801 |
| dinov2 | 0.0496 | 0.638 |
| dinov3 | 0.0289 | 0.828 |
| constant | 0.0591 | -0.441 |
| oracle | 0.0282 | 0.794 |

| difference (RMSE) | point | 95 % CI |
|---|---|---|
| resnet18 - constant | -0.0295 | [-0.0407, -0.0180] |
| dinov2 - constant | -0.0094 | [-0.0278, +0.0084] |
| dinov3 - constant | -0.0301 | [-0.0402, -0.0200] |
| oracle - constant | -0.0308 | [-0.0407, -0.0206] |
| resnet18 - oracle | +0.0013 | [-0.0037, +0.0065] |
| dinov2 - oracle | +0.0214 | [+0.0060, +0.0365] |
| dinov3 - oracle | +0.0007 | [-0.0023, +0.0040] |
| dinov2 - resnet18 | +0.0201 | [+0.0041, +0.0366] |
| dinov3 - resnet18 | -0.0006 | [-0.0047, +0.0035] |

| model | G1 beats constant | G2 beats surface oracle |
|---|---|---|
| resnet18 | PASS | FAIL |
| dinov2 | FAIL | FAIL |
| dinov3 | PASS | FAIL |

| surface | n | label mean | resnet18 | dinov2 | dinov3 | constant | oracle |
|---|---|---|---|---|---|---|---|
| asphalt | 342 | 0.074 | 0.020 | 0.055 | 0.020 | 0.046 | 0.016 |
| concrete | 53 | 0.082 | 0.008 | 0.064 | 0.025 | 0.040 | 0.009 |
| grass | 228 | 0.190 | 0.045 | 0.044 | 0.044 | 0.092 | 0.042 |
| gravel_loose | 44 | 0.107 | 0.022 | 0.030 | 0.023 | 0.024 | 0.034 |
| gravel_packed | 119 | 0.103 | 0.024 | 0.032 | 0.017 | 0.020 | 0.020 |
| transition | 38 | 0.114 | 0.025 | 0.064 | 0.025 | 0.038 | 0.038 |

# Gate report — Momega (982 REAL patches, 36 blocks)

Label mean 0.116, sd 0.055. Cluster bootstrap by block, 5000 resamples, paired.

| predictor | RMSE | Spearman |
|---|---|---|
| resnet18 | 0.0283 | 0.873 |
| dinov2 | 0.0303 | 0.853 |
| dinov3 | 0.0298 | 0.853 |
| constant | 0.0591 | -0.4 |
| oracle | 0.0307 | 0.785 |

| difference (RMSE) | point | 95 % CI |
|---|---|---|
| resnet18 - constant | -0.0308 | [-0.0394, -0.0214] |
| dinov2 - constant | -0.0288 | [-0.0384, -0.0185] |
| dinov3 - constant | -0.0294 | [-0.0389, -0.0189] |
| oracle - constant | -0.0285 | [-0.0377, -0.0192] |
| resnet18 - oracle | -0.0024 | [-0.0070, +0.0027] |
| dinov2 - oracle | -0.0003 | [-0.0028, +0.0027] |
| dinov3 - oracle | -0.0009 | [-0.0037, +0.0024] |
| dinov2 - resnet18 | +0.0020 | [-0.0024, +0.0055] |
| dinov3 - resnet18 | +0.0015 | [-0.0025, +0.0046] |

| model | G1 beats constant | G2 beats surface oracle |
|---|---|---|
| resnet18 | PASS | FAIL |
| dinov2 | PASS | FAIL |
| dinov3 | PASS | FAIL |

| surface | n | label mean | resnet18 | dinov2 | dinov3 | constant | oracle |
|---|---|---|---|---|---|---|---|
| asphalt | 364 | 0.074 | 0.011 | 0.014 | 0.014 | 0.046 | 0.011 |
| concrete | 74 | 0.093 | 0.021 | 0.029 | 0.030 | 0.042 | 0.039 |
| grass | 270 | 0.191 | 0.045 | 0.046 | 0.044 | 0.092 | 0.045 |
| gravel_loose | 75 | 0.104 | 0.022 | 0.030 | 0.034 | 0.025 | 0.025 |
| gravel_packed | 143 | 0.099 | 0.020 | 0.019 | 0.020 | 0.024 | 0.022 |
| transition | 56 | 0.114 | 0.036 | 0.035 | 0.037 | 0.044 | 0.044 |

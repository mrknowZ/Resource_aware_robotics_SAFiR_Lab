# Gate report — Momega (768 REAL patches, 29 blocks)

Label mean 0.095, sd 0.042. Cluster bootstrap by block, 5000 resamples, paired.

| predictor | RMSE | Spearman |
|---|---|---|
| resnet18 | 0.0240 | 0.796 |
| dinov2 | 0.0288 | 0.71 |
| dinov3 | 0.0300 | 0.691 |
| constant | 0.0436 | -0.383 |
| oracle | 0.0310 | 0.601 |

| difference (RMSE) | point | 95 % CI |
|---|---|---|
| resnet18 - constant | -0.0197 | [-0.0298, -0.0086] |
| dinov2 - constant | -0.0148 | [-0.0249, -0.0033] |
| dinov3 - constant | -0.0136 | [-0.0238, -0.0019] |
| oracle - constant | -0.0126 | [-0.0220, -0.0035] |
| resnet18 - oracle | -0.0071 | [-0.0112, -0.0026] |
| dinov2 - oracle | -0.0023 | [-0.0067, +0.0030] |
| dinov3 - oracle | -0.0010 | [-0.0058, +0.0042] |
| dinov2 - resnet18 | +0.0048 | [+0.0029, +0.0072] |
| dinov3 - resnet18 | +0.0061 | [+0.0038, +0.0086] |

| model | G1 beats constant | G2 beats surface oracle |
|---|---|---|
| resnet18 | PASS | PASS |
| dinov2 | PASS | FAIL |
| dinov3 | PASS | FAIL |

| surface | n | label mean | resnet18 | dinov2 | dinov3 | constant | oracle |
|---|---|---|---|---|---|---|---|
| asphalt | 368 | 0.074 | 0.011 | 0.018 | 0.020 | 0.026 | 0.011 |
| concrete | 74 | 0.093 | 0.025 | 0.029 | 0.030 | 0.038 | 0.039 |
| grass | 41 | 0.221 | 0.071 | 0.077 | 0.079 | 0.144 | 0.089 |
| gravel_loose | 78 | 0.104 | 0.019 | 0.028 | 0.029 | 0.025 | 0.023 |
| gravel_packed | 151 | 0.099 | 0.020 | 0.022 | 0.019 | 0.023 | 0.023 |
| transition | 56 | 0.114 | 0.031 | 0.037 | 0.043 | 0.049 | 0.049 |

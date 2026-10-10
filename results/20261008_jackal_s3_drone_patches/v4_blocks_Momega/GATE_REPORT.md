# Gate report — Momega (952 REAL patches, 28 blocks)

Label mean 0.118, sd 0.055. Cluster bootstrap by block, 5000 resamples, paired.

| predictor | RMSE | Spearman |
|---|---|---|
| resnet18 | 0.0322 | 0.825 |
| dinov2 | 0.0329 | 0.839 |
| dinov3 | 0.0328 | 0.84 |
| constant | 0.0605 | -0.404 |
| oracle | 0.0337 | 0.816 |

| difference (RMSE) | point | 95 % CI |
|---|---|---|
| resnet18 - constant | -0.0282 | [-0.0373, -0.0187] |
| dinov2 - constant | -0.0275 | [-0.0373, -0.0180] |
| dinov3 - constant | -0.0277 | [-0.0379, -0.0179] |
| oracle - constant | -0.0268 | [-0.0379, -0.0159] |
| resnet18 - oracle | -0.0015 | [-0.0060, +0.0028] |
| dinov2 - oracle | -0.0008 | [-0.0039, +0.0025] |
| dinov3 - oracle | -0.0009 | [-0.0041, +0.0024] |
| dinov2 - resnet18 | +0.0007 | [-0.0020, +0.0039] |
| dinov3 - resnet18 | +0.0006 | [-0.0026, +0.0041] |

| model | G1 beats constant | G2 beats surface oracle |
|---|---|---|
| resnet18 | PASS | FAIL |
| dinov2 | PASS | FAIL |
| dinov3 | PASS | FAIL |

| surface | n | label mean | resnet18 | dinov2 | dinov3 | constant | oracle |
|---|---|---|---|---|---|---|---|
| asphalt | 346 | 0.074 | 0.016 | 0.018 | 0.017 | 0.051 | 0.016 |
| concrete | 74 | 0.085 | 0.031 | 0.034 | 0.040 | 0.032 | 0.015 |
| grass | 281 | 0.188 | 0.047 | 0.048 | 0.047 | 0.089 | 0.047 |
| gravel_loose | 57 | 0.109 | 0.020 | 0.027 | 0.023 | 0.025 | 0.045 |
| gravel_packed | 130 | 0.103 | 0.024 | 0.020 | 0.019 | 0.020 | 0.022 |
| transition | 64 | 0.130 | 0.043 | 0.038 | 0.038 | 0.052 | 0.052 |

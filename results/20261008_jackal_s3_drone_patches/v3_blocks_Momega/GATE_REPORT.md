# Gate report — Momega (952 REAL patches, 28 blocks)

Label mean 0.118, sd 0.056. Cluster bootstrap by block, 5000 resamples, paired.

| predictor | RMSE | Spearman |
|---|---|---|
| resnet18 | 0.0324 | 0.826 |
| dinov2 | 0.0333 | 0.837 |
| dinov3 | 0.0333 | 0.837 |
| constant | 0.0607 | -0.401 |
| oracle | 0.0342 | 0.813 |

| difference (RMSE) | point | 95 % CI |
|---|---|---|
| resnet18 - constant | -0.0283 | [-0.0372, -0.0188] |
| dinov2 - constant | -0.0273 | [-0.0371, -0.0179] |
| dinov3 - constant | -0.0274 | [-0.0375, -0.0176] |
| oracle - constant | -0.0265 | [-0.0376, -0.0156] |
| resnet18 - oracle | -0.0018 | [-0.0065, +0.0025] |
| dinov2 - oracle | -0.0009 | [-0.0041, +0.0024] |
| dinov3 - oracle | -0.0009 | [-0.0042, +0.0025] |
| dinov2 - resnet18 | +0.0009 | [-0.0019, +0.0043] |
| dinov3 - resnet18 | +0.0009 | [-0.0024, +0.0047] |

| model | G1 beats constant | G2 beats surface oracle |
|---|---|---|
| resnet18 | PASS | FAIL |
| dinov2 | PASS | FAIL |
| dinov3 | PASS | FAIL |

| surface | n | label mean | resnet18 | dinov2 | dinov3 | constant | oracle |
|---|---|---|---|---|---|---|---|
| asphalt | 346 | 0.074 | 0.016 | 0.018 | 0.018 | 0.051 | 0.016 |
| concrete | 74 | 0.085 | 0.030 | 0.034 | 0.040 | 0.032 | 0.015 |
| grass | 281 | 0.187 | 0.047 | 0.049 | 0.048 | 0.089 | 0.047 |
| gravel_loose | 57 | 0.109 | 0.020 | 0.027 | 0.024 | 0.025 | 0.047 |
| gravel_packed | 130 | 0.103 | 0.024 | 0.020 | 0.019 | 0.021 | 0.022 |
| transition | 64 | 0.130 | 0.044 | 0.039 | 0.039 | 0.053 | 0.053 |

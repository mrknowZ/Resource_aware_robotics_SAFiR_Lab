# Gate report — Mz (230 REAL patches, 7 blocks)

Label mean 0.542, sd 0.172. Cluster bootstrap by block, 5000 resamples, paired.

| predictor | RMSE | Spearman |
|---|---|---|
| resnet18 | 0.1888 | -0.053 |
| dinov2 | 0.1867 | -0.044 |
| dinov3 | 0.1920 | -0.111 |
| constant | 0.1721 | None |
| oracle | 0.2058 | None |

| difference (RMSE) | point | 95 % CI |
|---|---|---|
| resnet18 - constant | +0.0168 | [-0.0050, +0.0380] |
| dinov2 - constant | +0.0147 | [-0.0093, +0.0445] |
| dinov3 - constant | +0.0199 | [+0.0030, +0.0404] |
| oracle - constant | +0.0337 | [-0.0114, +0.0767] |
| resnet18 - oracle | -0.0170 | [-0.0392, +0.0065] |
| dinov2 - oracle | -0.0191 | [-0.0435, +0.0052] |
| dinov3 - oracle | -0.0138 | [-0.0405, +0.0155] |
| dinov2 - resnet18 | -0.0021 | [-0.0162, +0.0093] |
| dinov3 - resnet18 | +0.0031 | [-0.0081, +0.0109] |

| model | G1 beats constant | G2 beats surface oracle |
|---|---|---|
| resnet18 | FAIL | FAIL |
| dinov2 | FAIL | FAIL |
| dinov3 | FAIL | FAIL |

| surface | n | label mean | resnet18 | dinov2 | dinov3 | constant | oracle |
|---|---|---|---|---|---|---|---|
| grass | 230 | 0.542 | 0.189 | 0.187 | 0.192 | 0.172 | 0.206 |

# Gate report — Mz (1233 REAL patches, 52 blocks)

Label mean 0.439, sd 0.239. Cluster bootstrap by block, 5000 resamples, paired.

| predictor | RMSE | Spearman |
|---|---|---|
| resnet18 | 0.2365 | 0.314 |
| dinov2 | 0.2294 | 0.432 |
| dinov3 | 0.2225 | 0.529 |
| constant | 0.2462 | None |
| oracle | 0.1980 | 0.623 |

| difference (RMSE) | point | 95 % CI |
|---|---|---|
| resnet18 - constant | -0.0096 | [-0.0207, +0.0013] |
| dinov2 - constant | -0.0167 | [-0.0232, -0.0104] |
| dinov3 - constant | -0.0237 | [-0.0301, -0.0173] |
| oracle - constant | -0.0481 | [-0.0613, -0.0355] |
| resnet18 - oracle | +0.0385 | [+0.0227, +0.0551] |
| dinov2 - oracle | +0.0314 | [+0.0203, +0.0429] |
| dinov3 - oracle | +0.0244 | [+0.0153, +0.0341] |
| dinov2 - resnet18 | -0.0071 | [-0.0178, +0.0035] |
| dinov3 - resnet18 | -0.0141 | [-0.0249, -0.0033] |

| model | G1 beats constant | G2 beats surface oracle |
|---|---|---|
| resnet18 | FAIL | FAIL |
| dinov2 | PASS | FAIL |
| dinov3 | PASS | FAIL |

| surface | n | label mean | resnet18 | dinov2 | dinov3 | constant | oracle |
|---|---|---|---|---|---|---|---|
| asphalt | 801 | 0.317 | 0.229 | 0.212 | 0.203 | 0.234 | 0.163 |
| grass | 432 | 0.665 | 0.250 | 0.258 | 0.255 | 0.267 | 0.250 |

# Gate report — Momega (230 REAL patches, 7 blocks)

Label mean 0.185, sd 0.032. Cluster bootstrap by block, 5000 resamples, paired.

| predictor | RMSE | Spearman |
|---|---|---|
| resnet18 | 0.0326 | 0.124 |
| dinov2 | 0.0384 | 0.071 |
| dinov3 | 0.0433 | 0.107 |
| constant | 0.1007 | None |
| oracle | 0.0504 | None |

| difference (RMSE) | point | 95 % CI |
|---|---|---|
| resnet18 - constant | -0.0681 | [-0.0813, -0.0498] |
| dinov2 - constant | -0.0623 | [-0.0723, -0.0501] |
| dinov3 - constant | -0.0574 | [-0.0661, -0.0466] |
| oracle - constant | -0.0503 | [-0.0754, -0.0226] |
| resnet18 - oracle | -0.0178 | [-0.0282, -0.0047] |
| dinov2 - oracle | -0.0120 | [-0.0292, +0.0063] |
| dinov3 - oracle | -0.0071 | [-0.0255, +0.0117] |
| dinov2 - resnet18 | +0.0058 | [-0.0014, +0.0114] |
| dinov3 - resnet18 | +0.0107 | [+0.0020, +0.0168] |

| model | G1 beats constant | G2 beats surface oracle |
|---|---|---|
| resnet18 | PASS | PASS |
| dinov2 | PASS | FAIL |
| dinov3 | PASS | FAIL |

| surface | n | label mean | resnet18 | dinov2 | dinov3 | constant | oracle |
|---|---|---|---|---|---|---|---|
| grass | 230 | 0.185 | 0.033 | 0.038 | 0.043 | 0.101 | 0.050 |

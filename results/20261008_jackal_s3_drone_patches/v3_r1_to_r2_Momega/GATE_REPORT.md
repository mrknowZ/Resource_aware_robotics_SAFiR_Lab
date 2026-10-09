# Gate report — Momega (255 REAL patches, 6 blocks)

Label mean 0.182, sd 0.034. Cluster bootstrap by block, 5000 resamples, paired.

| predictor | RMSE | Spearman |
|---|---|---|
| resnet18 | 0.0651 | 0.038 |
| dinov2 | 0.0514 | 0.128 |
| dinov3 | 0.0519 | 0.246 |
| constant | 0.0958 | None |
| oracle | 0.0696 | None |

| difference (RMSE) | point | 95 % CI |
|---|---|---|
| resnet18 - constant | -0.0308 | [-0.0602, -0.0063] |
| dinov2 - constant | -0.0444 | [-0.0713, -0.0227] |
| dinov3 - constant | -0.0439 | [-0.0709, -0.0229] |
| oracle - constant | -0.0262 | [-0.0626, +0.0009] |
| resnet18 - oracle | -0.0046 | [-0.0128, +0.0055] |
| dinov2 - oracle | -0.0182 | [-0.0276, -0.0077] |
| dinov3 - oracle | -0.0177 | [-0.0277, -0.0075] |
| dinov2 - resnet18 | -0.0136 | [-0.0165, -0.0103] |
| dinov3 - resnet18 | -0.0132 | [-0.0172, -0.0082] |

| model | G1 beats constant | G2 beats surface oracle |
|---|---|---|
| resnet18 | PASS | FAIL |
| dinov2 | PASS | PASS |
| dinov3 | PASS | PASS |

| surface | n | label mean | resnet18 | dinov2 | dinov3 | constant | oracle |
|---|---|---|---|---|---|---|---|
| grass | 255 | 0.182 | 0.065 | 0.051 | 0.052 | 0.096 | 0.070 |

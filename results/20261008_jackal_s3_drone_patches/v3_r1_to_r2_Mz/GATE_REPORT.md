# Gate report — Mz (255 REAL patches, 6 blocks)

Label mean 0.526, sd 0.170. Cluster bootstrap by block, 5000 resamples, paired.

| predictor | RMSE | Spearman |
|---|---|---|
| resnet18 | 0.1873 | -0.076 |
| dinov2 | 0.1925 | -0.177 |
| dinov3 | 0.1944 | -0.162 |
| constant | 0.1717 | None |
| oracle | 0.1810 | None |

| difference (RMSE) | point | 95 % CI |
|---|---|---|
| resnet18 - constant | +0.0156 | [-0.0200, +0.0517] |
| dinov2 - constant | +0.0208 | [-0.0303, +0.0705] |
| dinov3 - constant | +0.0227 | [-0.0237, +0.0671] |
| oracle - constant | +0.0093 | [-0.0249, +0.0428] |
| resnet18 - oracle | +0.0063 | [-0.0023, +0.0147] |
| dinov2 - oracle | +0.0116 | [-0.0096, +0.0316] |
| dinov3 - oracle | +0.0134 | [-0.0010, +0.0267] |
| dinov2 - resnet18 | +0.0052 | [-0.0107, +0.0205] |
| dinov3 - resnet18 | +0.0071 | [-0.0057, +0.0162] |

| model | G1 beats constant | G2 beats surface oracle |
|---|---|---|
| resnet18 | FAIL | FAIL |
| dinov2 | FAIL | FAIL |
| dinov3 | FAIL | FAIL |

| surface | n | label mean | resnet18 | dinov2 | dinov3 | constant | oracle |
|---|---|---|---|---|---|---|---|
| grass | 255 | 0.526 | 0.187 | 0.193 | 0.194 | 0.172 | 0.181 |

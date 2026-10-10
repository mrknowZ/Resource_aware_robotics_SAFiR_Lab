# Gate report — Momega (230 REAL patches, 6 blocks)

Label mean 0.181, sd 0.033. Cluster bootstrap by block, 5000 resamples, paired.

| predictor | RMSE | Spearman |
|---|---|---|
| resnet18 | 0.0406 | 0.058 |
| constant | 0.0963 | None |
| oracle | 0.0710 | None |

| difference (RMSE) | point | 95 % CI |
|---|---|---|
| resnet18 - constant | -0.0557 | [-0.0824, -0.0326] |
| oracle - constant | -0.0254 | [-0.0621, +0.0035] |
| resnet18 - oracle | -0.0303 | [-0.0359, -0.0206] |

| model | G1 beats constant | G2 beats surface oracle |
|---|---|---|
| resnet18 | PASS | PASS |

| surface | n | label mean | resnet18 | constant | oracle |
|---|---|---|---|---|---|
| grass | 230 | 0.181 | 0.041 | 0.096 | 0.071 |

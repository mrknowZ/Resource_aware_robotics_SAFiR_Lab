# Gate report — Momega (1365 REAL patches, 53 blocks)

Label mean 0.135, sd 0.078. Cluster bootstrap by block, 5000 resamples, paired.

| predictor | RMSE | Spearman |
|---|---|---|
| resnet18 | 0.0513 | 0.73 |
| dinov2 | 0.0453 | 0.738 |
| dinov3 | 0.0421 | 0.772 |
| constant | 0.0811 | None |
| oracle | 0.0388 | 0.696 |

| difference (RMSE) | point | 95 % CI |
|---|---|---|
| resnet18 - constant | -0.0298 | [-0.0394, -0.0195] |
| dinov2 - constant | -0.0358 | [-0.0436, -0.0272] |
| dinov3 - constant | -0.0389 | [-0.0459, -0.0315] |
| oracle - constant | -0.0423 | [-0.0478, -0.0365] |
| resnet18 - oracle | +0.0125 | [+0.0078, +0.0182] |
| dinov2 - oracle | +0.0066 | [+0.0038, +0.0101] |
| dinov3 - oracle | +0.0034 | [+0.0015, +0.0058] |
| dinov2 - resnet18 | -0.0059 | [-0.0087, -0.0035] |
| dinov3 - resnet18 | -0.0091 | [-0.0130, -0.0057] |

| model | G1 beats constant | G2 beats surface oracle |
|---|---|---|
| resnet18 | PASS | FAIL |
| dinov2 | PASS | FAIL |
| dinov3 | PASS | FAIL |

| surface | n | label mean | resnet18 | dinov2 | dinov3 | constant | oracle |
|---|---|---|---|---|---|---|---|
| asphalt | 801 | 0.076 | 0.046 | 0.034 | 0.027 | 0.038 | 0.014 |
| grass | 564 | 0.219 | 0.058 | 0.057 | 0.057 | 0.118 | 0.058 |

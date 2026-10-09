# Gate report — Mz (982 REAL patches, 36 blocks)

Label mean 0.536, sd 0.219. Cluster bootstrap by block, 5000 resamples, paired.

| predictor | RMSE | Spearman |
|---|---|---|
| resnet18 | 0.1808 | 0.564 |
| dinov2 | 0.1860 | 0.55 |
| dinov3 | 0.1890 | 0.525 |
| constant | 0.2206 | -0.194 |
| oracle | 0.1833 | 0.545 |

| difference (RMSE) | point | 95 % CI |
|---|---|---|
| resnet18 - constant | -0.0398 | [-0.0598, -0.0201] |
| dinov2 - constant | -0.0346 | [-0.0555, -0.0112] |
| dinov3 - constant | -0.0316 | [-0.0549, -0.0079] |
| oracle - constant | -0.0373 | [-0.0574, -0.0175] |
| resnet18 - oracle | -0.0025 | [-0.0157, +0.0117] |
| dinov2 - oracle | +0.0027 | [-0.0109, +0.0174] |
| dinov3 - oracle | +0.0057 | [-0.0083, +0.0193] |
| dinov2 - resnet18 | +0.0052 | [-0.0083, +0.0194] |
| dinov3 - resnet18 | +0.0082 | [-0.0065, +0.0225] |

| model | G1 beats constant | G2 beats surface oracle |
|---|---|---|
| resnet18 | PASS | FAIL |
| dinov2 | PASS | FAIL |
| dinov3 | PASS | FAIL |

| surface | n | label mean | resnet18 | dinov2 | dinov3 | constant | oracle |
|---|---|---|---|---|---|---|---|
| asphalt | 364 | 0.398 | 0.111 | 0.123 | 0.120 | 0.183 | 0.115 |
| concrete | 74 | 0.450 | 0.177 | 0.202 | 0.207 | 0.140 | 0.123 |
| grass | 270 | 0.559 | 0.186 | 0.200 | 0.211 | 0.186 | 0.193 |
| gravel_loose | 75 | 0.764 | 0.244 | 0.223 | 0.219 | 0.309 | 0.216 |
| gravel_packed | 143 | 0.717 | 0.253 | 0.239 | 0.240 | 0.303 | 0.252 |
| transition | 56 | 0.666 | 0.208 | 0.219 | 0.223 | 0.282 | 0.282 |

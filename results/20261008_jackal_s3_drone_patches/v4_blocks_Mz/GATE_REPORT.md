# Gate report — Mz (952 REAL patches, 28 blocks)

Label mean 0.532, sd 0.221. Cluster bootstrap by block, 5000 resamples, paired.

| predictor | RMSE | Spearman |
|---|---|---|
| resnet18 | 0.1895 | 0.596 |
| dinov2 | 0.2006 | 0.444 |
| dinov3 | 0.1993 | 0.457 |
| constant | 0.2421 | -0.392 |
| oracle | 0.1832 | 0.58 |

| difference (RMSE) | point | 95 % CI |
|---|---|---|
| resnet18 - constant | -0.0526 | [-0.0760, -0.0238] |
| dinov2 - constant | -0.0415 | [-0.0751, +0.0035] |
| dinov3 - constant | -0.0427 | [-0.0773, +0.0011] |
| oracle - constant | -0.0588 | [-0.0916, -0.0244] |
| resnet18 - oracle | +0.0063 | [-0.0096, +0.0222] |
| dinov2 - oracle | +0.0173 | [-0.0073, +0.0413] |
| dinov3 - oracle | +0.0161 | [-0.0065, +0.0377] |
| dinov2 - resnet18 | +0.0111 | [-0.0112, +0.0395] |
| dinov3 - resnet18 | +0.0098 | [-0.0121, +0.0373] |

| model | G1 beats constant | G2 beats surface oracle |
|---|---|---|
| resnet18 | PASS | FAIL |
| dinov2 | FAIL | FAIL |
| dinov3 | FAIL | FAIL |

| surface | n | label mean | resnet18 | dinov2 | dinov3 | constant | oracle |
|---|---|---|---|---|---|---|---|
| asphalt | 346 | 0.386 | 0.096 | 0.118 | 0.123 | 0.199 | 0.103 |
| concrete | 74 | 0.451 | 0.143 | 0.230 | 0.232 | 0.156 | 0.137 |
| grass | 281 | 0.532 | 0.181 | 0.202 | 0.200 | 0.160 | 0.168 |
| gravel_loose | 57 | 0.802 | 0.320 | 0.283 | 0.269 | 0.398 | 0.251 |
| gravel_packed | 130 | 0.767 | 0.289 | 0.277 | 0.273 | 0.368 | 0.264 |
| transition | 64 | 0.700 | 0.240 | 0.235 | 0.234 | 0.316 | 0.316 |

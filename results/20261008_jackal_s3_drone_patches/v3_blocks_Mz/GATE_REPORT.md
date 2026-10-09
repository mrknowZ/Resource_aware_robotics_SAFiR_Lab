# Gate report — Mz (952 REAL patches, 28 blocks)

Label mean 0.532, sd 0.226. Cluster bootstrap by block, 5000 resamples, paired.

| predictor | RMSE | Spearman |
|---|---|---|
| resnet18 | 0.1948 | 0.574 |
| dinov2 | 0.2074 | 0.432 |
| dinov3 | 0.2063 | 0.437 |
| constant | 0.2472 | -0.382 |
| oracle | 0.1908 | 0.561 |

| difference (RMSE) | point | 95 % CI |
|---|---|---|
| resnet18 - constant | -0.0523 | [-0.0775, -0.0219] |
| dinov2 - constant | -0.0398 | [-0.0741, +0.0063] |
| dinov3 - constant | -0.0409 | [-0.0762, +0.0039] |
| oracle - constant | -0.0563 | [-0.0883, -0.0232] |
| resnet18 - oracle | +0.0040 | [-0.0106, +0.0180] |
| dinov2 - oracle | +0.0166 | [-0.0088, +0.0420] |
| dinov3 - oracle | +0.0155 | [-0.0077, +0.0382] |
| dinov2 - resnet18 | +0.0126 | [-0.0100, +0.0409] |
| dinov3 - resnet18 | +0.0114 | [-0.0101, +0.0383] |

| model | G1 beats constant | G2 beats surface oracle |
|---|---|---|
| resnet18 | PASS | FAIL |
| dinov2 | FAIL | FAIL |
| dinov3 | FAIL | FAIL |

| surface | n | label mean | resnet18 | dinov2 | dinov3 | constant | oracle |
|---|---|---|---|---|---|---|---|
| asphalt | 346 | 0.386 | 0.103 | 0.123 | 0.127 | 0.202 | 0.109 |
| concrete | 74 | 0.450 | 0.153 | 0.236 | 0.242 | 0.162 | 0.143 |
| grass | 281 | 0.532 | 0.190 | 0.212 | 0.210 | 0.168 | 0.175 |
| gravel_loose | 57 | 0.801 | 0.318 | 0.290 | 0.275 | 0.404 | 0.272 |
| gravel_packed | 130 | 0.768 | 0.292 | 0.283 | 0.280 | 0.375 | 0.272 |
| transition | 64 | 0.699 | 0.244 | 0.241 | 0.240 | 0.322 | 0.322 |

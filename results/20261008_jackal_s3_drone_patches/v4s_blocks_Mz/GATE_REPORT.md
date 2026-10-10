# Gate report — Mz (824 REAL patches, 27 blocks)

Label mean 0.519, sd 0.220. Cluster bootstrap by block, 5000 resamples, paired.

| predictor | RMSE | Spearman |
|---|---|---|
| resnet18 | 0.1645 | 0.66 |
| dinov2 | 0.1973 | 0.482 |
| dinov3 | 0.2061 | 0.41 |
| constant | 0.2299 | -0.352 |
| oracle | 0.1757 | 0.593 |

| difference (RMSE) | point | 95 % CI |
|---|---|---|
| resnet18 - constant | -0.0654 | [-0.0997, -0.0288] |
| dinov2 - constant | -0.0326 | [-0.0787, +0.0232] |
| dinov3 - constant | -0.0238 | [-0.0752, +0.0382] |
| oracle - constant | -0.0542 | [-0.0807, -0.0263] |
| resnet18 - oracle | -0.0112 | [-0.0347, +0.0082] |
| dinov2 - oracle | +0.0216 | [-0.0196, +0.0714] |
| dinov3 - oracle | +0.0304 | [-0.0135, +0.0860] |
| dinov2 - resnet18 | +0.0328 | [-0.0027, +0.0793] |
| dinov3 - resnet18 | +0.0416 | [+0.0037, +0.0943] |

| model | G1 beats constant | G2 beats surface oracle |
|---|---|---|
| resnet18 | PASS | FAIL |
| dinov2 | FAIL | FAIL |
| dinov3 | FAIL | FAIL |

| surface | n | label mean | resnet18 | dinov2 | dinov3 | constant | oracle |
|---|---|---|---|---|---|---|---|
| asphalt | 342 | 0.384 | 0.096 | 0.181 | 0.189 | 0.173 | 0.102 |
| concrete | 53 | 0.417 | 0.109 | 0.162 | 0.189 | 0.155 | 0.097 |
| grass | 228 | 0.530 | 0.177 | 0.179 | 0.189 | 0.167 | 0.164 |
| gravel_loose | 44 | 0.798 | 0.220 | 0.238 | 0.241 | 0.366 | 0.276 |
| gravel_packed | 119 | 0.777 | 0.244 | 0.257 | 0.263 | 0.368 | 0.261 |
| transition | 38 | 0.687 | 0.240 | 0.221 | 0.230 | 0.314 | 0.314 |

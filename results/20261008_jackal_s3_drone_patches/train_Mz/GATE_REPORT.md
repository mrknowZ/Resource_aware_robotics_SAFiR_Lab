# Gate report — Mz (768 REAL patches, 29 blocks)

Label mean 0.539, sd 0.232. Cluster bootstrap by block, 5000 resamples, paired.

| predictor | RMSE | Spearman |
|---|---|---|
| resnet18 | 0.1773 | 0.667 |
| dinov2 | 0.1762 | 0.68 |
| dinov3 | 0.1807 | 0.66 |
| constant | 0.2400 | -0.328 |
| oracle | 0.1836 | 0.588 |

| difference (RMSE) | point | 95 % CI |
|---|---|---|
| resnet18 - constant | -0.0628 | [-0.0864, -0.0375] |
| dinov2 - constant | -0.0638 | [-0.0900, -0.0348] |
| dinov3 - constant | -0.0593 | [-0.0839, -0.0318] |
| oracle - constant | -0.0564 | [-0.0791, -0.0319] |
| resnet18 - oracle | -0.0064 | [-0.0267, +0.0145] |
| dinov2 - oracle | -0.0074 | [-0.0295, +0.0157] |
| dinov3 - oracle | -0.0029 | [-0.0237, +0.0181] |
| dinov2 - resnet18 | -0.0011 | [-0.0120, +0.0095] |
| dinov3 - resnet18 | +0.0035 | [-0.0108, +0.0192] |

| model | G1 beats constant | G2 beats surface oracle |
|---|---|---|
| resnet18 | PASS | FAIL |
| dinov2 | PASS | FAIL |
| dinov3 | PASS | FAIL |

| surface | n | label mean | resnet18 | dinov2 | dinov3 | constant | oracle |
|---|---|---|---|---|---|---|---|
| asphalt | 368 | 0.401 | 0.122 | 0.125 | 0.130 | 0.190 | 0.121 |
| concrete | 74 | 0.450 | 0.130 | 0.176 | 0.193 | 0.147 | 0.120 |
| grass | 41 | 0.657 | 0.216 | 0.205 | 0.207 | 0.248 | 0.205 |
| gravel_loose | 78 | 0.761 | 0.229 | 0.197 | 0.204 | 0.316 | 0.206 |
| gravel_packed | 151 | 0.722 | 0.247 | 0.238 | 0.234 | 0.306 | 0.252 |
| transition | 56 | 0.666 | 0.197 | 0.208 | 0.226 | 0.294 | 0.294 |

# Gate report — Mz (1365 REAL patches, 53 blocks)

Label mean 0.454, sd 0.239. Cluster bootstrap by block, 5000 resamples, paired.

| predictor | RMSE | Spearman |
|---|---|---|
| resnet18 | 0.2337 | 0.308 |
| dinov2 | 0.2216 | 0.534 |
| dinov3 | 0.2164 | 0.594 |
| constant | 0.2430 | None |
| oracle | 0.1980 | 0.612 |

| difference (RMSE) | point | 95 % CI |
|---|---|---|
| resnet18 - constant | -0.0093 | [-0.0195, +0.0008] |
| dinov2 - constant | -0.0213 | [-0.0275, -0.0152] |
| dinov3 - constant | -0.0266 | [-0.0319, -0.0212] |
| oracle - constant | -0.0449 | [-0.0576, -0.0323] |
| resnet18 - oracle | +0.0356 | [+0.0206, +0.0519] |
| dinov2 - oracle | +0.0236 | [+0.0119, +0.0359] |
| dinov3 - oracle | +0.0183 | [+0.0088, +0.0284] |
| dinov2 - resnet18 | -0.0121 | [-0.0217, -0.0026] |
| dinov3 - resnet18 | -0.0173 | [-0.0268, -0.0078] |

| model | G1 beats constant | G2 beats surface oracle |
|---|---|---|
| resnet18 | FAIL | FAIL |
| dinov2 | PASS | FAIL |
| dinov3 | PASS | FAIL |

| surface | n | label mean | resnet18 | dinov2 | dinov3 | constant | oracle |
|---|---|---|---|---|---|---|---|
| asphalt | 801 | 0.317 | 0.229 | 0.212 | 0.203 | 0.234 | 0.163 |
| grass | 564 | 0.650 | 0.241 | 0.234 | 0.234 | 0.255 | 0.239 |

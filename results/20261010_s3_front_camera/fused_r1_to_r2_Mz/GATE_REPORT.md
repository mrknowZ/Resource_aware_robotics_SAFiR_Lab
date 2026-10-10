# Gate report — Mz (230 REAL patches, 6 blocks)

Label mean 0.521, sd 0.152. Cluster bootstrap by block, 5000 resamples, paired.

| predictor | RMSE | Spearman |
|---|---|---|
| resnet18 | 0.1755 | -0.013 |
| constant | 0.1551 | None |
| oracle | 0.1692 | None |

| difference (RMSE) | point | 95 % CI |
|---|---|---|
| resnet18 - constant | +0.0204 | [-0.0244, +0.0611] |
| oracle - constant | +0.0141 | [-0.0230, +0.0479] |
| resnet18 - oracle | +0.0063 | [-0.0044, +0.0167] |

| model | G1 beats constant | G2 beats surface oracle |
|---|---|---|
| resnet18 | FAIL | FAIL |

| surface | n | label mean | resnet18 | constant | oracle |
|---|---|---|---|---|---|
| grass | 230 | 0.521 | 0.175 | 0.155 | 0.169 |

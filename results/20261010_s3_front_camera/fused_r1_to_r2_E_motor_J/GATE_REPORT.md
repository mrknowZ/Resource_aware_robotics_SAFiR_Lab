# Gate report — E_motor_J (230 REAL patches, 6 blocks)

Label mean 174.081, sd 27.385. Cluster bootstrap by block, 5000 resamples, paired.

| predictor | RMSE | Spearman |
|---|---|---|
| resnet18 | 60.3273 | -0.113 |
| constant | 68.0291 | None |
| oracle | 71.0122 | None |

| difference (RMSE) | point | 95 % CI |
|---|---|---|
| resnet18 - constant | -7.7017 | [-27.0441, +13.4849] |
| oracle - constant | +2.9832 | [-16.8016, +20.2435] |
| resnet18 - oracle | -10.6849 | [-19.2318, -0.4694] |

| model | G1 beats constant | G2 beats surface oracle |
|---|---|---|
| resnet18 | FAIL | PASS |

| surface | n | label mean | resnet18 | constant | oracle |
|---|---|---|---|---|---|
| grass | 230 | 174.081 | 60.327 | 68.029 | 71.012 |

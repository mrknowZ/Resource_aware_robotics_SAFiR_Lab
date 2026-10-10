# Gate report — E_motor_J (952 REAL patches, 28 blocks)

Label mean 131.369, sd 46.822. Cluster bootstrap by block, 5000 resamples, paired.

| predictor | RMSE | Spearman |
|---|---|---|
| resnet18 | 33.4637 | 0.716 |
| dinov2 | 35.6737 | 0.679 |
| dinov3 | 35.1868 | 0.663 |
| constant | 50.5018 | -0.447 |
| oracle | 36.0651 | 0.727 |

| difference (RMSE) | point | 95 % CI |
|---|---|---|
| resnet18 - constant | -17.0381 | [-23.8192, -10.5036] |
| dinov2 - constant | -14.8281 | [-22.1564, -7.8372] |
| dinov3 - constant | -15.3150 | [-22.6825, -7.9942] |
| oracle - constant | -14.4367 | [-23.6032, -4.7122] |
| resnet18 - oracle | -2.6014 | [-8.5805, +1.4700] |
| dinov2 - oracle | -0.3913 | [-6.5234, +5.9774] |
| dinov3 - oracle | -0.8782 | [-6.8879, +5.6212] |
| dinov2 - resnet18 | +2.2101 | [-1.4955, +7.8092] |
| dinov3 - resnet18 | +1.7232 | [-2.1858, +7.6075] |

| model | G1 beats constant | G2 beats surface oracle |
|---|---|---|
| resnet18 | PASS | FAIL |
| dinov2 | PASS | FAIL |
| dinov3 | PASS | FAIL |

| surface | n | label mean | resnet18 | dinov2 | dinov3 | constant | oracle |
|---|---|---|---|---|---|---|---|
| asphalt | 346 | 107.538 | 19.116 | 19.885 | 20.414 | 30.557 | 17.348 |
| concrete | 74 | 137.337 | 40.565 | 38.094 | 38.411 | 43.427 | 70.677 |
| grass | 281 | 181.921 | 44.705 | 46.945 | 45.663 | 71.829 | 42.835 |
| gravel_loose | 57 | 125.474 | 28.787 | 15.162 | 16.216 | 17.217 | 28.562 |
| gravel_packed | 130 | 81.735 | 27.698 | 43.839 | 42.638 | 54.486 | 26.254 |
| transition | 64 | 137.419 | 41.326 | 36.468 | 37.093 | 41.978 | 41.978 |

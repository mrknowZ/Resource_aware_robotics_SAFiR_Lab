# Route-level outcomes from the drone prior map — model dinov3 (REAL, Addendum I)

Train s3 (map flown 7 Oct) → routes driven 26 Sep (s1, asphalt) and 4 Oct (s2, grass) on the same ground.

## 10 m chunks — n = 29 (s1 20, s2 9)

| output | measured mean | RMSE model | RMSE constant | RMSE surface oracle | model − constant | model − oracle |
|---|---|---|---|---|---|---|
| Energy E (J) | 780 | 273 (MAPE 36.8 %) | 291 (37.0 %) | 206 (24.4 %) | -17 [-78, +42] INCONCLUSIVE | +68 [+36, +102] FAIL |
| Mean vibration Mz | 0.412 | 0.171 | 0.215 | 0.123 | -0.044 [-0.064, -0.026] PASS | +0.048 [+0.025, +0.073] FAIL |
| Time T (s) = length / commanded speed | 20.9 | 2.11 (MAPE 10.0 %, bias -2.09 s) | – | – | – | – |
| Time T (s) = length / (speed ratio × commanded), ratio 0.898 learned on s3 | 20.9 | 0.33 (MAPE 1.0 %, bias +0.05 s) | – | – | – | – |

EXPLORATORY day calibration (first 2 chunks of each day set the energy scale; later 25 chunks): energy MAPE 36.0 % → 17.4 %; RMSE difference -70 J [-159, +15] INCONCLUSIVE.

## 20 m chunks — n = 15 (s1 10, s2 5)

| output | measured mean | RMSE model | RMSE constant | RMSE surface oracle | model − constant | model − oracle |
|---|---|---|---|---|---|---|
| Energy E (J) | 1518 | 526 (MAPE 36.7 %) | 562 (36.6 %) | 409 (25.1 %) | -37 [-200, +127] INCONCLUSIVE | +117 [+49, +193] FAIL |
| Mean vibration Mz | 0.418 | 0.156 | 0.209 | 0.116 | -0.053 [-0.069, -0.037] PASS | +0.040 [+0.014, +0.066] FAIL |
| Time T (s) = length / commanded speed | 38.8 | 3.96 (MAPE 10.1 %, bias -3.91 s) | – | – | – | – |
| Time T (s) = length / (speed ratio × commanded), ratio 0.898 learned on s3 | 38.8 | 0.63 (MAPE 1.0 %, bias +0.04 s) | – | – | – | – |

EXPLORATORY day calibration (first 2 chunks of each day set the energy scale; later 11 chunks): energy MAPE 32.1 % → 15.0 %; RMSE difference -43 J [-379, +243] INCONCLUSIVE.


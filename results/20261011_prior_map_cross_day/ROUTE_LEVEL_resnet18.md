# Route-level outcomes from the drone prior map — model resnet18 (REAL, Addendum I)

Train s3 (map flown 7 Oct) → routes driven 26 Sep (s1, asphalt) and 4 Oct (s2, grass) on the same ground.

## 10 m chunks — n = 29 (s1 20, s2 9)

| output | measured mean | RMSE model | RMSE constant | RMSE surface oracle | model − constant | model − oracle |
|---|---|---|---|---|---|---|
| Energy E (J) | 780 | 248 (MAPE 29.5 %) | 291 (37.0 %) | 206 (24.4 %) | -43 [-130, +46] INCONCLUSIVE | +42 [+5, +76] FAIL |
| Mean vibration Mz | 0.412 | 0.176 | 0.215 | 0.123 | -0.040 [-0.065, -0.017] PASS | +0.053 [+0.032, +0.077] FAIL |
| Time T (s) = length / commanded speed | 20.9 | 2.11 (MAPE 10.0 %, bias -2.09 s) | – | – | – | – |
| Time T (s) = length / (speed ratio × commanded), ratio 0.898 learned on s3 | 20.9 | 0.33 (MAPE 1.0 %, bias +0.05 s) | – | – | – | – |

EXPLORATORY day calibration (first 2 chunks of each day set the energy scale; later 25 chunks): energy MAPE 29.4 % → 16.6 %; RMSE difference -73 J [-143, +4] INCONCLUSIVE.

## 20 m chunks — n = 15 (s1 10, s2 5)

| output | measured mean | RMSE model | RMSE constant | RMSE surface oracle | model − constant | model − oracle |
|---|---|---|---|---|---|---|
| Energy E (J) | 1518 | 474 (MAPE 29.8 %) | 562 (36.6 %) | 409 (25.1 %) | -89 [-307, +130] INCONCLUSIVE | +65 [-4, +125] INCONCLUSIVE |
| Mean vibration Mz | 0.418 | 0.161 | 0.209 | 0.116 | -0.048 [-0.073, -0.021] PASS | +0.045 [+0.027, +0.066] FAIL |
| Time T (s) = length / commanded speed | 38.8 | 3.96 (MAPE 10.1 %, bias -3.91 s) | – | – | – | – |
| Time T (s) = length / (speed ratio × commanded), ratio 0.898 learned on s3 | 38.8 | 0.63 (MAPE 1.0 %, bias +0.04 s) | – | – | – | – |

EXPLORATORY day calibration (first 2 chunks of each day set the energy scale; later 11 chunks): energy MAPE 24.6 % → 14.5 %; RMSE difference +6 J [-307, +300] INCONCLUSIVE.


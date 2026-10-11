# Prior-map cross-day test (Addendum I) — REAL Jackal, 2026-10-11

Images: s3 drone mosaic (7 Oct) for every session. Train: s3 (952 patches). Test: s1 (26 Sep, asphalt) + s2
(4 Oct, grass), driven on the SAME ground on other days; s1/s2 positions LiDAR-registered (≈ ±1 m).
Seeds averaged. Bootstrap over 10 m stretches. Δ = RMSE(model) − RMSE(baseline); PASS = CI < 0.

## Mz (n = 1116)

| predictor | RMSE | − constant [95 % CI] | verdict | − oracle [95 % CI] | verdict | Spearman s1 / s2 | bias s1 / s2 |
|---|---|---|---|---|---|---|---|
| constant | 0.255 | – | – | – | – | – | 0.224 / -0.103 |
| surface_oracle | 0.186 | -0.069 [-0.091, -0.048] | PASS | – | – | – | 0.078 / -0.103 |
| dinov2 | 0.222 | -0.033 [-0.049, -0.017] | PASS | 0.036 [0.022, 0.052] | FAIL | 0.14 / 0.05 | 0.153 / -0.105 |
| dinov3 | 0.227 | -0.028 [-0.045, -0.011] | PASS | 0.041 [0.023, 0.061] | FAIL | 0.14 / 0.01 | 0.162 / -0.082 |
| resnet18 | 0.231 | -0.024 [-0.046, -0.001] | PASS | 0.045 [0.026, 0.067] | FAIL | 0.16 / 0.10 | 0.153 / -0.125 |

## Momega (n = 1116)

| predictor | RMSE | − constant [95 % CI] | verdict | − oracle [95 % CI] | verdict | Spearman s1 / s2 | bias s1 / s2 |
|---|---|---|---|---|---|---|---|
| constant | 0.0655 | – | – | – | – | – | 0.0435 / -0.0853 |
| surface_oracle | 0.0280 | -0.0375 [-0.0418, -0.0334] | PASS | – | – | – | -0.0005 / -0.0161 |
| dinov2 | 0.0331 | -0.0324 [-0.0380, -0.0262] | PASS | 0.0051 [0.0019, 0.0094] | FAIL | 0.28 / 0.13 | 0.0163 / -0.0170 |
| dinov3 | 0.0324 | -0.0330 [-0.0384, -0.0271] | PASS | 0.0044 [0.0013, 0.0084] | FAIL | 0.24 / 0.16 | 0.0149 / -0.0160 |
| resnet18 | 0.0322 | -0.0333 [-0.0379, -0.0284] | PASS | 0.0042 [0.0020, 0.0069] | FAIL | 0.26 / 0.09 | 0.0095 / -0.0214 |

## E_motor_J (n = 1116)

| predictor | RMSE | − constant [95 % CI] | verdict | − oracle [95 % CI] | verdict | Spearman s1 / s2 | bias s1 / s2 |
|---|---|---|---|---|---|---|---|
| constant | 50.3 | – | – | – | – | – | 37.5 / -23.0 |
| surface_oracle | 42.0 | -8.3 [-16.9, 0.3] | INCONCLUSIVE | – | – | – | 13.7 / 27.5 |
| dinov2 | 48.6 | -1.6 [-8.5, 5.5] | INCONCLUSIVE | 6.6 [2.7, 11.1] | FAIL | 0.07 / -0.02 | 31.7 / 27.9 |
| dinov3 | 49.3 | -1.0 [-8.4, 6.1] | INCONCLUSIVE | 7.3 [3.9, 11.4] | FAIL | 0.06 / 0.08 | 31.7 / 30.2 |
| resnet18 | 46.9 | -3.3 [-13.2, 7.9] | INCONCLUSIVE | 5.0 [0.6, 9.3] | FAIL | 0.21 / 0.04 | 23.1 / 36.9 |


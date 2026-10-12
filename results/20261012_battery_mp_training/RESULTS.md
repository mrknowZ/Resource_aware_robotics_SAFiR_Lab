# Battery energy (paper Mp) — REAL Jackal, steady labels

Only STEADY label windows (no speed change, acceleration, turning or joystick change). Seeds averaged.
Baselines from each fold's training samples. Δ = RMSE(model) − RMSE(baseline); PASS = whole 95 % CI < 0.

## J1 — within session 3 (5 folds, 40 m blocks): E_batt_J (n = 571)

| predictor | RMSE | − constant [95 % CI] | verdict | − surface oracle [95 % CI] | verdict | ranking within a surface (Spearman) |
|---|---|---|---|---|---|---|
| constant | 55.7 | – | – | – | – | nan |
| surface_oracle | 48.8 | -6.9 [-13.9, 0.6] | INCONCLUSIVE | – | – | nan |
| dinov2 | 50.3 | -5.5 [-12.2, 1.4] | INCONCLUSIVE | 1.4 [-2.2, 4.5] | INCONCLUSIVE | -0.19 |
| dinov3 | 49.6 | -6.1 [-13.7, 1.1] | INCONCLUSIVE | 0.8 [-2.7, 4.0] | INCONCLUSIVE | -0.25 |
| resnet18 | 49.6 | -6.1 [-12.6, 0.6] | INCONCLUSIVE | 0.7 [-2.4, 3.7] | INCONCLUSIVE | -0.18 |

## J1 — within session 3 (5 folds, 40 m blocks): E_batt_drive_J (n = 571)

| predictor | RMSE | − constant [95 % CI] | verdict | − surface oracle [95 % CI] | verdict | ranking within a surface (Spearman) |
|---|---|---|---|---|---|---|
| constant | 56.7 | – | – | – | – | nan |
| surface_oracle | 49.1 | -7.6 [-15.0, 0.2] | INCONCLUSIVE | – | – | nan |
| dinov2 | 50.7 | -6.0 [-12.9, 1.0] | INCONCLUSIVE | 1.6 [-2.1, 4.9] | INCONCLUSIVE | -0.19 |
| dinov3 | 50.3 | -6.5 [-14.4, 1.0] | INCONCLUSIVE | 1.2 [-2.5, 4.6] | INCONCLUSIVE | -0.25 |
| resnet18 | 50.7 | -6.1 [-12.7, 0.6] | INCONCLUSIVE | 1.6 [-1.8, 4.6] | INCONCLUSIVE | -0.17 |

## J2 — drone map of 7 Oct → drives of 26 Sep and 4 Oct: E_batt_J (n = 897)

| predictor | RMSE | − constant [95 % CI] | verdict | − surface oracle [95 % CI] | verdict | ranking within a surface (Spearman) |
|---|---|---|---|---|---|---|
| constant | 54.4 | – | – | – | – | nan |
| surface_oracle | 47.8 | -6.6 [-18.2, 6.9] | INCONCLUSIVE | – | – | nan |
| dinov2 | 49.0 | -5.4 [-16.2, 7.6] | INCONCLUSIVE | 1.2 [-1.7, 3.8] | INCONCLUSIVE | -0.02 |
| dinov3 | 51.3 | -3.1 [-17.1, 13.1] | INCONCLUSIVE | 3.5 [-0.4, 8.0] | INCONCLUSIVE | 0.00 |
| resnet18 | 51.8 | -2.6 [-18.4, 14.9] | INCONCLUSIVE | 4.0 [-1.0, 8.3] | INCONCLUSIVE | 0.04 |

## J2 — drone map of 7 Oct → drives of 26 Sep and 4 Oct: E_batt_drive_J (n = 897)

| predictor | RMSE | − constant [95 % CI] | verdict | − surface oracle [95 % CI] | verdict | ranking within a surface (Spearman) |
|---|---|---|---|---|---|---|
| constant | 55.2 | – | – | – | – | nan |
| surface_oracle | 51.5 | -3.7 [-16.2, 9.6] | INCONCLUSIVE | – | – | nan |
| dinov2 | 54.9 | -0.3 [-12.0, 12.1] | INCONCLUSIVE | 3.4 [0.8, 5.9] | FAIL | -0.01 |
| dinov3 | 56.5 | 1.3 [-13.6, 17.1] | INCONCLUSIVE | 5.0 [1.3, 9.2] | FAIL | 0.00 |
| resnet18 | 56.4 | 1.2 [-15.7, 19.1] | INCONCLUSIVE | 4.9 [-0.6, 9.5] | INCONCLUSIVE | 0.08 |


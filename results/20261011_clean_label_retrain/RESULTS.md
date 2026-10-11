# Clean-label retraining (Addendum J) — REAL Jackal

Only STEADY label windows (no speed change, acceleration, turning or joystick change). Seeds averaged.
Baselines from each fold's training samples. Δ = RMSE(model) − RMSE(baseline); PASS = whole 95 % CI < 0.

## J1 — within session 3 (5 folds, 40 m blocks): Mz (n = 571)

| predictor | RMSE | − constant [95 % CI] | verdict | − surface oracle [95 % CI] | verdict | ranking within a surface (Spearman) |
|---|---|---|---|---|---|---|
| constant | 0.240 | – | – | – | – | nan |
| surface_oracle | 0.196 | -0.043 [-0.069, -0.017] | PASS | – | – | nan |
| dinov2 | 0.217 | -0.022 [-0.046, -0.003] | PASS | 0.021 [-0.017, 0.058] | INCONCLUSIVE | -0.07 |
| dinov3 | 0.205 | -0.035 [-0.054, -0.018] | PASS | 0.008 [-0.021, 0.038] | INCONCLUSIVE | -0.08 |
| resnet18 | 0.210 | -0.030 [-0.054, -0.003] | PASS | 0.014 [-0.012, 0.038] | INCONCLUSIVE | 0.05 |

## J1 — within session 3 (5 folds, 40 m blocks): Momega (n = 571)

| predictor | RMSE | − constant [95 % CI] | verdict | − surface oracle [95 % CI] | verdict | ranking within a surface (Spearman) |
|---|---|---|---|---|---|---|
| constant | 0.0533 | – | – | – | – | nan |
| surface_oracle | 0.0235 | -0.0298 [-0.0385, -0.0211] | PASS | – | – | nan |
| dinov2 | 0.0293 | -0.0239 [-0.0319, -0.0168] | PASS | 0.0059 [0.0023, 0.0094] | FAIL | -0.04 |
| dinov3 | 0.0290 | -0.0243 [-0.0325, -0.0165] | PASS | 0.0055 [0.0021, 0.0088] | FAIL | 0.07 |
| resnet18 | 0.0227 | -0.0305 [-0.0393, -0.0225] | PASS | -0.0008 [-0.0049, 0.0036] | INCONCLUSIVE | 0.12 |

## J2 — drone map of 7 Oct → drives of 26 Sep and 4 Oct: Mz (n = 897)

| predictor | RMSE | − constant [95 % CI] | verdict | − surface oracle [95 % CI] | verdict | ranking within a surface (Spearman) |
|---|---|---|---|---|---|---|
| constant | 0.249 | – | – | – | – | nan |
| surface_oracle | 0.177 | -0.072 [-0.090, -0.055] | PASS | – | – | nan |
| dinov2 | 0.225 | -0.024 [-0.038, -0.011] | PASS | 0.047 [0.033, 0.065] | FAIL | 0.08 |
| dinov3 | 0.218 | -0.031 [-0.046, -0.016] | PASS | 0.041 [0.023, 0.062] | FAIL | 0.16 |
| resnet18 | 0.217 | -0.033 [-0.052, -0.014] | PASS | 0.039 [0.024, 0.059] | FAIL | 0.15 |

## J2 — drone map of 7 Oct → drives of 26 Sep and 4 Oct: Momega (n = 897)

| predictor | RMSE | − constant [95 % CI] | verdict | − surface oracle [95 % CI] | verdict | ranking within a surface (Spearman) |
|---|---|---|---|---|---|---|
| constant | 0.0696 | – | – | – | – | nan |
| surface_oracle | 0.0285 | -0.0411 [-0.0488, -0.0328] | PASS | – | – | nan |
| dinov2 | 0.0322 | -0.0374 [-0.0465, -0.0270] | PASS | 0.0037 [0.0006, 0.0080] | FAIL | 0.23 |
| dinov3 | 0.0318 | -0.0378 [-0.0473, -0.0270] | PASS | 0.0033 [0.0001, 0.0077] | FAIL | 0.23 |
| resnet18 | 0.0314 | -0.0382 [-0.0453, -0.0307] | PASS | 0.0029 [0.0013, 0.0045] | FAIL | 0.07 |


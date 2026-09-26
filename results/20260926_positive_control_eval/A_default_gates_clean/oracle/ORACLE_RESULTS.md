# H4 surface-type oracle vs constant (148 samples, 14 runs, 5000 cluster-by-run resamples)

Leave-one-run-out. The oracle predicts each held-out sample by its surface's training-fold mean Mz (fallback: training-fold mean overall, if the surface is unseen in training).

| | RMSE | MAE |
|---|---|---|
| oracle | 0.26185 | 0.16283 |
| constant | 0.42957 | 0.36427 |

d(RMSE) = -0.16772  95% CI [-0.24167, -0.12086]
d(MAE)  = -0.20144  95% CI [-0.24941, -0.16309]

H4 PASS: the 95% CI of the RMSE difference excludes 0.

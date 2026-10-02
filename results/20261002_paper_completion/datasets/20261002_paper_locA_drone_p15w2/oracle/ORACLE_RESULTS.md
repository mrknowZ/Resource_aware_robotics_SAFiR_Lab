# H4 surface-type oracle vs constant (514 samples, 8 runs, 5000 cluster-by-run resamples)

Leave-one-run-out. The oracle predicts each held-out sample by its surface's training-fold mean Mz (fallback: training-fold mean overall, if the surface is unseen in training).

| | RMSE | MAE |
|---|---|---|
| oracle | 0.52118 | 0.36139 |
| constant | 0.69332 | 0.56957 |

d(RMSE) = -0.17214  95% CI [-0.22131, -0.12258]
d(MAE)  = -0.20818  95% CI [-0.23959, -0.17402]

H4 PASS: the 95% CI of the RMSE difference excludes 0.

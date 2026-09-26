# H4 surface-type oracle vs constant (249 samples, 14 runs, 5000 cluster-by-run resamples)

Leave-one-run-out. The oracle predicts each held-out sample by its surface's training-fold mean Mz (fallback: training-fold mean overall, if the surface is unseen in training).

| | RMSE | MAE |
|---|---|---|
| oracle | 0.32651 | 0.20959 |
| constant | 0.59201 | 0.48922 |

d(RMSE) = -0.26550  95% CI [-0.32347, -0.21285]
d(MAE)  = -0.27963  95% CI [-0.32168, -0.24041]

H4 PASS: the 95% CI of the RMSE difference excludes 0.

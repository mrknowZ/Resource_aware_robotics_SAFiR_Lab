# H4 surface-type oracle vs constant (135 samples, 7 runs, 5000 cluster-by-run resamples)

Leave-one-run-out. The oracle predicts each held-out sample by its surface's training-fold mean Mz (fallback: training-fold mean overall, if the surface is unseen in training).

| | RMSE | MAE |
|---|---|---|
| oracle | 0.34150 | 0.24411 |
| constant | 0.53713 | 0.41863 |

d(RMSE) = -0.19563  95% CI [-0.26017, -0.12998]
d(MAE)  = -0.17452  95% CI [-0.22046, -0.12512]

H4 PASS: the 95% CI of the RMSE difference excludes 0.

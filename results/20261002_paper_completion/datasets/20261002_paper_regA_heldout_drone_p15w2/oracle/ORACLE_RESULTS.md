# H4 surface-type oracle vs constant (552 samples, 8 runs, 5000 cluster-by-run resamples)

Leave-one-run-out. The oracle predicts each held-out sample by its surface's training-fold mean Mz (fallback: training-fold mean overall, if the surface is unseen in training).

| | RMSE | MAE |
|---|---|---|
| oracle | 0.45561 | 0.32343 |
| constant | 0.67456 | 0.55380 |

d(RMSE) = -0.21895  95% CI [-0.28322, -0.14849]
d(MAE)  = -0.23036  95% CI [-0.28123, -0.17465]

H4 PASS: the 95% CI of the RMSE difference excludes 0.

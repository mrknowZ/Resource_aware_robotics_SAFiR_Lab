# H4 surface-type oracle vs constant (142 samples, 7 runs, 5000 cluster-by-run resamples)

Leave-one-run-out. The oracle predicts each held-out sample by its surface's training-fold mean Mz (fallback: training-fold mean overall, if the surface is unseen in training).

| | RMSE | MAE |
|---|---|---|
| oracle | 0.33616 | 0.23682 |
| constant | 0.54101 | 0.42577 |

d(RMSE) = -0.20484  95% CI [-0.26918, -0.13659]
d(MAE)  = -0.18896  95% CI [-0.23805, -0.14132]

H4 PASS: the 95% CI of the RMSE difference excludes 0.

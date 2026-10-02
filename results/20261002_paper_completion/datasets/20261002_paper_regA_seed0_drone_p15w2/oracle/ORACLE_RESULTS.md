# H4 surface-type oracle vs constant (949 samples, 14 runs, 5000 cluster-by-run resamples)

Leave-one-run-out. The oracle predicts each held-out sample by its surface's training-fold mean Mz (fallback: training-fold mean overall, if the surface is unseen in training).

| | RMSE | MAE |
|---|---|---|
| oracle | 0.47740 | 0.32602 |
| constant | 0.70937 | 0.58651 |

d(RMSE) = -0.23197  95% CI [-0.27332, -0.18879]
d(MAE)  = -0.26049  95% CI [-0.28969, -0.23240]

H4 PASS: the 95% CI of the RMSE difference excludes 0.

# H4 surface-type oracle vs constant (444 samples, 7 runs, 5000 cluster-by-run resamples)

Leave-one-run-out. The oracle predicts each held-out sample by its surface's training-fold mean Mz (fallback: training-fold mean overall, if the surface is unseen in training).

| | RMSE | MAE |
|---|---|---|
| oracle | 0.50059 | 0.34197 |
| constant | 0.70070 | 0.58523 |

d(RMSE) = -0.20011  95% CI [-0.26759, -0.12622]
d(MAE)  = -0.24326  95% CI [-0.30523, -0.17430]

H4 PASS: the 95% CI of the RMSE difference excludes 0.

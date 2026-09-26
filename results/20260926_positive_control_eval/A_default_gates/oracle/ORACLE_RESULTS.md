# H4 surface-type oracle vs constant (155 samples, 14 runs, 5000 cluster-by-run resamples)

Leave-one-run-out. The oracle predicts each held-out sample by its surface's training-fold mean Mz (fallback: training-fold mean overall, if the surface is unseen in training).

| | RMSE | MAE |
|---|---|---|
| oracle | 0.26151 | 0.16550 |
| constant | 0.43618 | 0.37450 |

d(RMSE) = -0.17467  95% CI [-0.24470, -0.13033]
d(MAE)  = -0.20899  95% CI [-0.25373, -0.17275]

H4 PASS: the 95% CI of the RMSE difference excludes 0.

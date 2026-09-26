# H4 surface-type oracle vs constant (237 samples, 14 runs, 5000 cluster-by-run resamples)

Leave-one-run-out. The oracle predicts each held-out sample by its surface's training-fold mean Mz (fallback: training-fold mean overall, if the surface is unseen in training).

| | RMSE | MAE |
|---|---|---|
| oracle | 0.32784 | 0.20743 |
| constant | 0.58128 | 0.47639 |

d(RMSE) = -0.25344  95% CI [-0.32412, -0.19058]
d(MAE)  = -0.26897  95% CI [-0.32055, -0.22320]

H4 PASS: the 95% CI of the RMSE difference excludes 0.

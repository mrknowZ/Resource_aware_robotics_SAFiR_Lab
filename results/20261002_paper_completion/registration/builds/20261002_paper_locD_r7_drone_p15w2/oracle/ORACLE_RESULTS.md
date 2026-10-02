# H4 surface-type oracle vs constant (500 samples, 7 runs, 5000 cluster-by-run resamples)

Leave-one-run-out. The oracle predicts each held-out sample by its surface's training-fold mean Mz (fallback: training-fold mean overall, if the surface is unseen in training).

| | RMSE | MAE |
|---|---|---|
| oracle | 0.49003 | 0.33581 |
| constant | 0.73615 | 0.61643 |

d(RMSE) = -0.24612  95% CI [-0.30304, -0.17784]
d(MAE)  = -0.28062  95% CI [-0.32420, -0.23324]

H4 PASS: the 95% CI of the RMSE difference excludes 0.

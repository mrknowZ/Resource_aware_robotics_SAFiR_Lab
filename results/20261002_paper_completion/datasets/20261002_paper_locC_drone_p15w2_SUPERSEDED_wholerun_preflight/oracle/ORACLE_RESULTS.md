# H4 surface-type oracle vs constant (193 samples, 3 runs, 5000 cluster-by-run resamples)

Leave-one-run-out. The oracle predicts each held-out sample by its surface's training-fold mean Mz (fallback: training-fold mean overall, if the surface is unseen in training).

| | RMSE | MAE |
|---|---|---|
| oracle | 0.47635 | 0.34864 |
| constant | 0.67270 | 0.58613 |

d(RMSE) = -0.19635  95% CI [-0.20606, -0.18697]
d(MAE)  = -0.23749  95% CI [-0.24292, -0.23302]

H4 PASS: the 95% CI of the RMSE difference excludes 0.

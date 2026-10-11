# H4 surface-type oracle vs constant (575 samples, 8 runs, 5000 cluster-by-run resamples)

Leave-one-run-out. The oracle predicts each held-out sample by its surface's training-fold mean Mz (fallback: training-fold mean overall, if the surface is unseen in training).

| | RMSE | MAE |
|---|---|---|
| oracle | 0.41567 | 0.27537 |
| constant | 0.63643 | 0.54494 |

d(RMSE) = -0.22076  95% CI [-0.26547, -0.17995]
d(MAE)  = -0.26957  95% CI [-0.29889, -0.24252]

H4 PASS: the 95% CI of the RMSE difference excludes 0.

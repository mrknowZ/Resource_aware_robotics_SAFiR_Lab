# H4 surface-type oracle vs constant (440 samples, 8 runs, 5000 cluster-by-run resamples)

Leave-one-run-out. The oracle predicts each held-out sample by its surface's training-fold mean Mz (fallback: training-fold mean overall, if the surface is unseen in training).

| | RMSE | MAE |
|---|---|---|
| oracle | 0.53158 | 0.36875 |
| constant | 0.75504 | 0.63740 |

d(RMSE) = -0.22346  95% CI [-0.29187, -0.14013]
d(MAE)  = -0.26866  95% CI [-0.31823, -0.21303]

H4 PASS: the 95% CI of the RMSE difference excludes 0.

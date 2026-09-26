# H4 surface-type oracle vs constant (120 samples, 9 runs, 5000 cluster-by-run resamples)

Leave-one-run-out. The oracle predicts each held-out sample by its surface's training-fold mean Mz (fallback: training-fold mean overall, if the surface is unseen in training).

| | RMSE | MAE |
|---|---|---|
| oracle | 0.13509 | 0.07622 |
| constant | 0.13363 | 0.07091 |

d(RMSE) = +0.00146  95% CI [-0.01739, +0.03965]
d(MAE)  = +0.00531  95% CI [-0.02142, +0.03975]

H4 not established: the 95% CI of the RMSE difference does not exclude 0.

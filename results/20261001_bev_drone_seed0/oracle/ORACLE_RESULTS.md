# H4 surface-type oracle vs constant (584 samples, 14 runs, 5000 cluster-by-run resamples)

Leave-one-run-out. The oracle predicts each held-out sample by its surface's training-fold mean Mz (fallback: training-fold mean overall, if the surface is unseen in training).

| | RMSE | MAE |
|---|---|---|
| oracle | 0.45322 | 0.30797 |
| constant | 0.70287 | 0.57890 |

d(RMSE) = -0.24964  95% CI [-0.29102, -0.21002]
d(MAE)  = -0.27093  95% CI [-0.30104, -0.24370]

H4 PASS: the 95% CI of the RMSE difference excludes 0.

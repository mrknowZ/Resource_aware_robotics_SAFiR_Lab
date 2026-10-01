# H4 surface-type oracle vs constant (345 samples, 8 runs, 5000 cluster-by-run resamples)

Leave-one-run-out. The oracle predicts each held-out sample by its surface's training-fold mean Mz (fallback: training-fold mean overall, if the surface is unseen in training).

| | RMSE | MAE |
|---|---|---|
| oracle | 0.43068 | 0.30815 |
| constant | 0.64242 | 0.53061 |

d(RMSE) = -0.21175  95% CI [-0.26945, -0.15012]
d(MAE)  = -0.22246  95% CI [-0.26270, -0.17837]

H4 PASS: the 95% CI of the RMSE difference excludes 0.

# H4 surface-type oracle vs constant (286 samples, 4 runs, 5000 cluster-by-run resamples)

Leave-one-run-out. The oracle predicts each held-out sample by its surface's training-fold mean Mz (fallback: training-fold mean overall, if the surface is unseen in training).

| | RMSE | MAE |
|---|---|---|
| oracle | 0.48478 | 0.33125 |
| constant | 0.69274 | 0.57637 |

d(RMSE) = -0.20796  95% CI [-0.27540, -0.12611]
d(MAE)  = -0.24512  95% CI [-0.29369, -0.19653]

H4 PASS: the 95% CI of the RMSE difference excludes 0.

# H4 surface-type oracle vs constant (429 samples, 7 runs, 5000 cluster-by-run resamples)

Leave-one-run-out. The oracle predicts each held-out sample by its surface's training-fold mean Mz (fallback: training-fold mean overall, if the surface is unseen in training).

| | RMSE | MAE |
|---|---|---|
| oracle | 0.50277 | 0.36423 |
| constant | 0.68528 | 0.58713 |

d(RMSE) = -0.18251  95% CI [-0.21789, -0.15056]
d(MAE)  = -0.22290  95% CI [-0.25054, -0.19294]

H4 PASS: the 95% CI of the RMSE difference excludes 0.

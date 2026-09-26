# Bootstrap intervals (135 samples, 7 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.20987 | [-0.24408, -0.16890] | -0.18716 | [-0.22785, -0.13719] | +0.822 | [+0.73, +0.89] | YES |
| dinov2 | -0.17663 | [-0.22657, -0.12130] | -0.13551 | [-0.17915, -0.08760] | +0.783 | [+0.72, +0.84] | YES |
| dinov3 | -0.12103 | [-0.14709, -0.08876] | -0.08921 | [-0.12103, -0.05875] | +0.750 | [+0.65, +0.83] | YES |
| colour ridge | -0.18026 | [-0.25990, -0.08290] | -0.13266 | [-0.20052, -0.05193] | +0.752 | [+0.62, +0.84] | YES |

Constant predictor: RMSE 0.53132, MAE 0.41285, pooled ρ -0.160 [-0.36, +0.12] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

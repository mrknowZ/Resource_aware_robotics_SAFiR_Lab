# Bootstrap intervals (560 samples, 14 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.28493 | [-0.33520, -0.24120] | -0.30939 | [-0.34956, -0.27410] | +0.808 | [+0.77, +0.84] | YES |
| dinov2 | -0.28249 | [-0.34345, -0.23044] | -0.28840 | [-0.33632, -0.24679] | +0.825 | [+0.79, +0.85] | YES |
| dinov3 | -0.28519 | [-0.33690, -0.23783] | -0.27760 | [-0.31893, -0.24189] | +0.824 | [+0.79, +0.85] | YES |
| colour ridge | -0.13328 | [-0.18717, -0.07253] | -0.16169 | [-0.20795, -0.10858] | +0.674 | [+0.59, +0.75] | YES |

Constant predictor: RMSE 0.69367, MAE 0.57415, pooled ρ -0.067 [-0.17, +0.03] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

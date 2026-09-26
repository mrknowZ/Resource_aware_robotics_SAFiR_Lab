# Bootstrap intervals (120 samples, 9 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | +0.17201 | [+0.09124, +0.27512] | +0.21619 | [+0.14926, +0.27799] | -0.074 | [-0.37, +0.25] | no |
| colour ridge | +0.00394 | [-0.00181, +0.01477] | +0.00397 | [-0.00464, +0.01645] | -0.236 | [-0.52, +0.21] | no |

Constant predictor: RMSE 0.13509, MAE 0.07100, pooled ρ -0.144 [-0.46, +0.25] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

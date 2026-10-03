# Bootstrap intervals (1379 samples, 22 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | +0.04969 | [+0.01519, +0.08278] | +0.03079 | [-0.00781, +0.06711] | -0.265 | [-0.46, -0.07] | no |
| dinov2 | +0.04256 | [+0.01199, +0.07249] | +0.03282 | [+0.00112, +0.06187] | -0.322 | [-0.45, -0.16] | no |
| dinov3 | +0.03619 | [+0.00465, +0.06877] | +0.02379 | [-0.00783, +0.05507] | -0.261 | [-0.42, -0.08] | no |

Constant predictor: RMSE 0.40397, MAE 0.35641, pooled ρ -0.564 [-0.68, -0.34] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

# Bootstrap intervals (952 samples, 28 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.05231 | [-0.07746, -0.02194] | -0.05158 | [-0.07877, -0.02253] | +0.574 | [+0.40, +0.67] | YES |
| dinov2 | -0.03976 | [-0.07414, +0.00634] | -0.03242 | [-0.06976, +0.01086] | +0.432 | [+0.14, +0.61] | no |
| dinov3 | -0.04087 | [-0.07623, +0.00389] | -0.03174 | [-0.06839, +0.00888] | +0.437 | [+0.16, +0.60] | no |

Constant predictor: RMSE 0.24716, MAE 0.19373, pooled ρ -0.393 [-0.59, -0.01] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

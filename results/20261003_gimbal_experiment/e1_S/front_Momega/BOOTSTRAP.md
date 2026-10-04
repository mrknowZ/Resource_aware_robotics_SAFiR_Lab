# Bootstrap intervals (1456 samples, 23 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.03618 | [-0.04737, -0.02646] | -0.03461 | [-0.04428, -0.02513] | +0.652 | [+0.59, +0.72] | YES |
| dinov2 | -0.03159 | [-0.04029, -0.02335] | -0.02724 | [-0.03628, -0.01848] | +0.602 | [+0.53, +0.68] | YES |
| dinov3 | -0.03340 | [-0.04213, -0.02560] | -0.02889 | [-0.03743, -0.02052] | +0.619 | [+0.55, +0.69] | YES |

Constant predictor: RMSE 0.16018, MAE 0.12333, pooled ρ -0.287 [-0.33, -0.23] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

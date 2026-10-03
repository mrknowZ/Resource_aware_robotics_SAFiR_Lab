# Bootstrap intervals (1501 samples, 22 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.42555 | [-0.46664, -0.38146] | -0.40353 | [-0.43555, -0.37049] | +0.899 | [+0.89, +0.91] | YES |
| dinov2 | -0.30574 | [-0.34387, -0.26296] | -0.29542 | [-0.32664, -0.26122] | +0.837 | [+0.82, +0.85] | YES |
| dinov3 | -0.30837 | [-0.34454, -0.26762] | -0.30258 | [-0.33265, -0.26926] | +0.841 | [+0.82, +0.86] | YES |

Constant predictor: RMSE 0.69470, MAE 0.57282, pooled ρ -0.030 [-0.06, +0.02] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

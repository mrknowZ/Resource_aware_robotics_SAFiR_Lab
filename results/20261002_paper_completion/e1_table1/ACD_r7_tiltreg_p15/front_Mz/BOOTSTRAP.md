# Bootstrap intervals (1443 samples, 22 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.40212 | [-0.44743, -0.35615] | -0.39514 | [-0.42853, -0.36159] | +0.889 | [+0.87, +0.90] | YES |
| dinov2 | -0.26422 | [-0.31481, -0.21124] | -0.27127 | [-0.30881, -0.23307] | +0.808 | [+0.76, +0.84] | YES |
| dinov3 | -0.27393 | [-0.32641, -0.21961] | -0.28387 | [-0.32161, -0.24460] | +0.805 | [+0.75, +0.84] | YES |

Constant predictor: RMSE 0.70608, MAE 0.59338, pooled ρ -0.034 [-0.07, +0.02] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

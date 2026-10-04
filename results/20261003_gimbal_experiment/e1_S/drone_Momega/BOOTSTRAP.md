# Bootstrap intervals (1456 samples, 23 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.05980 | [-0.07096, -0.04817] | -0.05088 | [-0.06128, -0.04054] | +0.772 | [+0.73, +0.81] | YES |
| dinov2 | -0.06011 | [-0.07047, -0.04925] | -0.05142 | [-0.06037, -0.04223] | +0.783 | [+0.74, +0.82] | YES |
| dinov3 | -0.06222 | [-0.07228, -0.05131] | -0.05237 | [-0.06088, -0.04385] | +0.783 | [+0.75, +0.82] | YES |

Constant predictor: RMSE 0.16018, MAE 0.12333, pooled ρ -0.287 [-0.33, -0.23] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

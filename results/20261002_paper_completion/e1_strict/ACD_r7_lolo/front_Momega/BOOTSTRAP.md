# Bootstrap intervals (1380 samples, 22 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.04309 | [-0.05855, -0.02821] | -0.04139 | [-0.05431, -0.02847] | +0.691 | [+0.62, +0.76] | YES |
| dinov2 | -0.04168 | [-0.05355, -0.02908] | -0.03753 | [-0.04756, -0.02687] | +0.670 | [+0.58, +0.76] | YES |
| dinov3 | -0.04563 | [-0.05767, -0.03345] | -0.04106 | [-0.05138, -0.03029] | +0.691 | [+0.62, +0.76] | YES |

Constant predictor: RMSE 0.15988, MAE 0.12661, pooled ρ -0.294 [-0.33, -0.19] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

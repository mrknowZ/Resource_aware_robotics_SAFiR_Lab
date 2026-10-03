# Bootstrap intervals (1380 samples, 22 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.04557 | [-0.05481, -0.03629] | -0.03977 | [-0.04915, -0.03044] | +0.704 | [+0.65, +0.76] | YES |
| dinov2 | -0.05317 | [-0.06555, -0.04140] | -0.04898 | [-0.05973, -0.03843] | +0.738 | [+0.68, +0.79] | YES |
| dinov3 | -0.05305 | [-0.06454, -0.04209] | -0.04837 | [-0.05854, -0.03848] | +0.723 | [+0.67, +0.77] | YES |

Constant predictor: RMSE 0.15988, MAE 0.12661, pooled ρ -0.294 [-0.33, -0.19] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

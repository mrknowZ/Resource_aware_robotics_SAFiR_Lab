# Bootstrap intervals (482 samples, 7 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.12495 | [-0.15176, -0.09904] | -0.10980 | [-0.12842, -0.09321] | +0.923 | [+0.91, +0.94] | YES |
| dinov2 | -0.07891 | [-0.09624, -0.05888] | -0.06923 | [-0.08288, -0.05561] | +0.860 | [+0.83, +0.89] | YES |
| dinov3 | -0.08354 | [-0.10282, -0.06219] | -0.07434 | [-0.08982, -0.05932] | +0.858 | [+0.83, +0.89] | YES |

Constant predictor: RMSE 0.16539, MAE 0.13499, pooled ρ -0.048 [-0.11, +0.02] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

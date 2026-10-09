# Bootstrap intervals (982 samples, 36 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.03083 | [-0.03939, -0.02144] | -0.02969 | [-0.03750, -0.02167] | +0.873 | [+0.78, +0.89] | YES |
| dinov2 | -0.02881 | [-0.03837, -0.01847] | -0.02789 | [-0.03702, -0.01874] | +0.853 | [+0.76, +0.88] | YES |
| dinov3 | -0.02935 | [-0.03888, -0.01890] | -0.02783 | [-0.03691, -0.01862] | +0.853 | [+0.76, +0.88] | YES |

Constant predictor: RMSE 0.05912, MAE 0.04841, pooled ρ -0.449 [-0.64, -0.02] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

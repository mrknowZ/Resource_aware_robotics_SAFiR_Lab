# Bootstrap intervals (1380 samples, 22 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.19530 | [-0.23989, -0.14796] | -0.24112 | [-0.27835, -0.20306] | +0.740 | [+0.69, +0.78] | YES |
| dinov2 | -0.21657 | [-0.26304, -0.16823] | -0.24614 | [-0.28642, -0.20523] | +0.776 | [+0.72, +0.82] | YES |
| dinov3 | -0.22532 | [-0.27076, -0.17856] | -0.25769 | [-0.29516, -0.21801] | +0.760 | [+0.72, +0.79] | YES |

Constant predictor: RMSE 0.71139, MAE 0.59974, pooled ρ -0.097 [-0.18, +0.01] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

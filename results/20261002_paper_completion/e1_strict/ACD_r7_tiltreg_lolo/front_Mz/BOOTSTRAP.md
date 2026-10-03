# Bootstrap intervals (1443 samples, 22 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.21893 | [-0.28541, -0.15307] | -0.26822 | [-0.31837, -0.21711] | +0.771 | [+0.70, +0.82] | YES |
| dinov2 | -0.21777 | [-0.27055, -0.16177] | -0.22793 | [-0.26635, -0.18760] | +0.761 | [+0.69, +0.81] | YES |
| dinov3 | -0.23009 | [-0.28225, -0.17411] | -0.24258 | [-0.28020, -0.20333] | +0.762 | [+0.70, +0.81] | YES |

Constant predictor: RMSE 0.70746, MAE 0.59351, pooled ρ -0.063 [-0.15, +0.02] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

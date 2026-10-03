# Bootstrap intervals (1443 samples, 22 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.04851 | [-0.05898, -0.03778] | -0.04358 | [-0.05373, -0.03353] | +0.731 | [+0.69, +0.78] | YES |
| dinov2 | -0.05626 | [-0.06809, -0.04472] | -0.04934 | [-0.05923, -0.03977] | +0.746 | [+0.70, +0.78] | YES |
| dinov3 | -0.05771 | [-0.06892, -0.04698] | -0.05043 | [-0.05979, -0.04141] | +0.747 | [+0.71, +0.78] | YES |

Constant predictor: RMSE 0.15823, MAE 0.12457, pooled ρ -0.255 [-0.31, -0.17] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

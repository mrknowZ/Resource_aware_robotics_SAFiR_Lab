# Bootstrap intervals (982 samples, 36 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.03982 | [-0.05978, -0.02008] | -0.04021 | [-0.06215, -0.01832] | +0.564 | [+0.40, +0.65] | YES |
| dinov2 | -0.03460 | [-0.05549, -0.01121] | -0.03171 | [-0.05484, -0.00627] | +0.550 | [+0.35, +0.65] | YES |
| dinov3 | -0.03164 | [-0.05487, -0.00794] | -0.03112 | [-0.05486, -0.00677] | +0.525 | [+0.31, +0.65] | YES |

Constant predictor: RMSE 0.22061, MAE 0.17319, pooled ρ -0.216 [-0.40, +0.09] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

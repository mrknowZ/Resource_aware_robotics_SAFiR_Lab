# Bootstrap intervals (237 samples, 14 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.05707 | [-0.06974, -0.04516] | -0.04850 | [-0.05792, -0.04034] | +0.851 | [+0.81, +0.88] | YES |
| dinov2 | -0.06159 | [-0.07512, -0.04811] | -0.05127 | [-0.06104, -0.04299] | +0.875 | [+0.84, +0.91] | YES |
| dinov3 | -0.05416 | [-0.06605, -0.04224] | -0.04463 | [-0.05424, -0.03638] | +0.848 | [+0.80, +0.89] | YES |
| colour ridge | -0.02018 | [-0.02722, -0.01309] | -0.02044 | [-0.02864, -0.01311] | +0.668 | [+0.56, +0.77] | YES |

Constant predictor: RMSE 0.10068, MAE 0.07750, pooled ρ -0.125 [-0.27, +0.05] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

# Bootstrap intervals (57 samples, 10 runs, 3000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.00011 | [-0.00156, +0.00249] | +0.00041 | [-0.00077, +0.00219] | -0.111 | [-0.57, +0.40] | no |
| dinov2 | +0.00071 | [-0.00017, +0.00239] | +0.00138 | [+0.00031, +0.00264] | -0.252 | [-0.65, +0.39] | no |
| dinov3 | +0.00187 | [-0.00013, +0.00459] | +0.00274 | [+0.00042, +0.00471] | -0.124 | [-0.45, +0.42] | no |
| colour ridge | +0.00030 | [-0.00016, +0.00113] | +0.00038 | [-0.00051, +0.00124] | -0.280 | [-0.58, +0.27] | no |

Constant predictor: RMSE 0.00740, MAE 0.00478, pooled ρ -0.475 [-0.74, -0.00] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

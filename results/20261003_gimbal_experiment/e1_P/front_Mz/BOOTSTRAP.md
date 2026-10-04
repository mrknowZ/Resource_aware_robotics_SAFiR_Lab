# Bootstrap intervals (1456 samples, 23 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.38046 | [-0.41611, -0.34538] | -0.39157 | [-0.42312, -0.36027] | +0.884 | [+0.87, +0.90] | YES |
| dinov2 | -0.21558 | [-0.25758, -0.17246] | -0.23856 | [-0.27228, -0.20439] | +0.766 | [+0.71, +0.81] | YES |
| dinov3 | -0.22652 | [-0.26403, -0.18905] | -0.25249 | [-0.28288, -0.22302] | +0.774 | [+0.73, +0.81] | YES |

Constant predictor: RMSE 0.69647, MAE 0.58749, pooled ρ -0.065 [-0.11, -0.00] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

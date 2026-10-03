# Bootstrap intervals (1379 samples, 22 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.21200 | [-0.24130, -0.18185] | -0.20132 | [-0.22828, -0.17378] | +0.921 | [+0.88, +0.94] | YES |
| dinov2 | -0.13256 | [-0.15913, -0.10391] | -0.12868 | [-0.15458, -0.10130] | +0.785 | [+0.69, +0.83] | YES |
| dinov3 | -0.14177 | [-0.16797, -0.11412] | -0.13674 | [-0.16359, -0.10967] | +0.791 | [+0.69, +0.84] | YES |

Constant predictor: RMSE 0.33606, MAE 0.28984, pooled ρ -0.053 [-0.11, +0.01] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

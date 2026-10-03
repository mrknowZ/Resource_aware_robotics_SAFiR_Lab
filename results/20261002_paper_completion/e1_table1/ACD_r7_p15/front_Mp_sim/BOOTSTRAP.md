# Bootstrap intervals (1379 samples, 22 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.21167 | [-0.23906, -0.18520] | -0.20029 | [-0.22453, -0.17685] | +0.915 | [+0.86, +0.93] | YES |
| dinov2 | -0.09589 | [-0.12196, -0.06827] | -0.08882 | [-0.11329, -0.06319] | +0.700 | [+0.59, +0.76] | YES |
| dinov3 | -0.10945 | [-0.13313, -0.08397] | -0.10232 | [-0.12698, -0.07729] | +0.733 | [+0.63, +0.78] | YES |

Constant predictor: RMSE 0.33606, MAE 0.28984, pooled ρ -0.053 [-0.11, +0.01] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

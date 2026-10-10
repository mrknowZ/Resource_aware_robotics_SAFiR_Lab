# Bootstrap intervals (952 samples, 28 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.02823 | [-0.03727, -0.01865] | -0.02782 | [-0.03769, -0.01732] | +0.825 | [+0.68, +0.85] | YES |
| dinov2 | -0.02755 | [-0.03729, -0.01798] | -0.02710 | [-0.03720, -0.01684] | +0.839 | [+0.70, +0.87] | YES |
| dinov3 | -0.02766 | [-0.03788, -0.01794] | -0.02676 | [-0.03705, -0.01651] | +0.840 | [+0.71, +0.87] | YES |

Constant predictor: RMSE 0.06047, MAE 0.05056, pooled ρ -0.349 [-0.66, +0.05] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

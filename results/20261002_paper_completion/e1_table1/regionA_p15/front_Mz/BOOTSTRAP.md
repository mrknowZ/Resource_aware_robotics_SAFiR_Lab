# Bootstrap intervals (1437 samples, 22 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.40189 | [-0.44608, -0.35495] | -0.38246 | [-0.41800, -0.34678] | +0.891 | [+0.88, +0.90] | YES |
| dinov2 | -0.28729 | [-0.32376, -0.24592] | -0.27972 | [-0.31216, -0.24533] | +0.831 | [+0.81, +0.85] | YES |
| dinov3 | -0.29298 | [-0.32642, -0.25456] | -0.29100 | [-0.32201, -0.25727] | +0.836 | [+0.81, +0.85] | YES |

Constant predictor: RMSE 0.67582, MAE 0.55844, pooled ρ -0.051 [-0.09, -0.00] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

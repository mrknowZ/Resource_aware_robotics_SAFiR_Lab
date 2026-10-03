# Bootstrap intervals (1501 samples, 22 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.38067 | [-0.42352, -0.33362] | -0.37158 | [-0.40452, -0.33631] | +0.879 | [+0.86, +0.89] | YES |
| dinov2 | -0.29545 | [-0.33185, -0.25581] | -0.29615 | [-0.32541, -0.26561] | +0.815 | [+0.80, +0.84] | YES |
| dinov3 | -0.29836 | [-0.33791, -0.25626] | -0.30194 | [-0.33265, -0.26976] | +0.821 | [+0.80, +0.84] | YES |

Constant predictor: RMSE 0.69470, MAE 0.57282, pooled ρ -0.030 [-0.06, +0.02] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

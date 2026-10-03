# Bootstrap intervals (493 samples, 8 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.34139 | [-0.42324, -0.24635] | -0.34453 | [-0.38974, -0.29828] | +0.856 | [+0.81, +0.88] | YES |
| dinov2 | -0.25670 | [-0.32346, -0.19027] | -0.23272 | [-0.28554, -0.18697] | +0.818 | [+0.78, +0.84] | YES |
| dinov3 | -0.25760 | [-0.32371, -0.18818] | -0.23419 | [-0.28435, -0.18635] | +0.813 | [+0.77, +0.84] | YES |

Constant predictor: RMSE 0.67569, MAE 0.55731, pooled ρ -0.038 [-0.09, +0.01] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

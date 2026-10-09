# Bootstrap intervals (768 samples, 29 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.06276 | [-0.08638, -0.03753] | -0.06017 | [-0.08661, -0.03158] | +0.667 | [+0.50, +0.73] | YES |
| dinov2 | -0.06383 | [-0.09002, -0.03483] | -0.06313 | [-0.08985, -0.03329] | +0.680 | [+0.52, +0.74] | YES |
| dinov3 | -0.05927 | [-0.08390, -0.03176] | -0.05663 | [-0.08219, -0.02951] | +0.660 | [+0.49, +0.72] | YES |

Constant predictor: RMSE 0.24002, MAE 0.19089, pooled ρ -0.354 [-0.51, +0.01] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

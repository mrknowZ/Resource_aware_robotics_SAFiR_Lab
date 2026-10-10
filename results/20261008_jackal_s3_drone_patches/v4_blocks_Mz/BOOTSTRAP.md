# Bootstrap intervals (952 samples, 28 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.05257 | [-0.07596, -0.02379] | -0.05302 | [-0.08049, -0.02412] | +0.596 | [+0.43, +0.68] | YES |
| dinov2 | -0.04148 | [-0.07506, +0.00354] | -0.03421 | [-0.07147, +0.00882] | +0.444 | [+0.14, +0.62] | no |
| dinov3 | -0.04274 | [-0.07729, +0.00108] | -0.03374 | [-0.06967, +0.00628] | +0.457 | [+0.18, +0.62] | no |

Constant predictor: RMSE 0.24205, MAE 0.19009, pooled ρ -0.403 [-0.60, -0.01] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

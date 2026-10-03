# Bootstrap intervals (1443 samples, 22 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.08553 | [-0.09887, -0.07304] | -0.07587 | [-0.08607, -0.06653] | +0.896 | [+0.87, +0.91] | YES |
| dinov2 | -0.06285 | [-0.07621, -0.05016] | -0.05796 | [-0.06864, -0.04762] | +0.819 | [+0.78, +0.85] | YES |
| dinov3 | -0.06417 | [-0.07716, -0.05201] | -0.05854 | [-0.06882, -0.04871] | +0.817 | [+0.78, +0.84] | YES |

Constant predictor: RMSE 0.15533, MAE 0.12235, pooled ρ -0.032 [-0.07, +0.01] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

# Bootstrap intervals (1379 samples, 22 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | +0.06596 | [+0.04240, +0.08793] | +0.05397 | [+0.02593, +0.08157] | -0.403 | [-0.55, -0.18] | no |
| dinov2 | +0.06254 | [+0.03649, +0.08879] | +0.05071 | [+0.02414, +0.07814] | -0.322 | [-0.47, -0.13] | no |
| dinov3 | +0.04173 | [+0.02183, +0.06269] | +0.03143 | [+0.00997, +0.05400] | -0.200 | [-0.33, -0.04] | no |

Constant predictor: RMSE 0.40397, MAE 0.35641, pooled ρ -0.564 [-0.68, -0.34] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

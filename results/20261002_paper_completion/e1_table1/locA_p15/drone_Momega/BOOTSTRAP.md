# Bootstrap intervals (493 samples, 8 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.07734 | [-0.09607, -0.05501] | -0.06787 | [-0.07731, -0.05710] | +0.875 | [+0.84, +0.90] | YES |
| dinov2 | -0.05482 | [-0.06695, -0.04002] | -0.04602 | [-0.05659, -0.03592] | +0.819 | [+0.76, +0.86] | YES |
| dinov3 | -0.05432 | [-0.06676, -0.03927] | -0.04652 | [-0.05645, -0.03621] | +0.819 | [+0.76, +0.86] | YES |

Constant predictor: RMSE 0.14156, MAE 0.10856, pooled ρ -0.013 [-0.07, +0.05] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

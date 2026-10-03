# Bootstrap intervals (493 samples, 8 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.09091 | [-0.10273, -0.07663] | -0.07615 | [-0.08417, -0.06694] | +0.929 | [+0.90, +0.95] | YES |
| dinov2 | -0.04392 | [-0.05241, -0.03508] | -0.03415 | [-0.04038, -0.02767] | +0.810 | [+0.74, +0.86] | YES |
| dinov3 | -0.05184 | [-0.06121, -0.04122] | -0.04202 | [-0.04949, -0.03398] | +0.822 | [+0.77, +0.86] | YES |

Constant predictor: RMSE 0.14156, MAE 0.10856, pooled ρ -0.013 [-0.07, +0.05] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

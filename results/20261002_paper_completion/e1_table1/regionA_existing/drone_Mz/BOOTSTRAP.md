# Bootstrap intervals (888 samples, 22 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.31626 | [-0.35656, -0.27458] | -0.31703 | [-0.35201, -0.28355] | +0.855 | [+0.83, +0.87] | YES |
| dinov2 | -0.29418 | [-0.33851, -0.25163] | -0.27688 | [-0.31395, -0.24253] | +0.834 | [+0.81, +0.85] | YES |
| dinov3 | -0.29781 | [-0.34334, -0.25458] | -0.27871 | [-0.31731, -0.24391] | +0.835 | [+0.81, +0.86] | YES |

Constant predictor: RMSE 0.66485, MAE 0.54994, pooled ρ -0.024 [-0.09, +0.04] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

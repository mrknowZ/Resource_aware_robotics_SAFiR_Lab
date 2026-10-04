# Bootstrap intervals (1456 samples, 23 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.45939 | [-0.49718, -0.42204] | -0.44330 | [-0.47465, -0.41200] | +0.927 | [+0.91, +0.94] | YES |
| dinov2 | -0.33625 | [-0.37372, -0.29846] | -0.34468 | [-0.37687, -0.31326] | +0.870 | [+0.85, +0.89] | YES |
| dinov3 | -0.34006 | [-0.37884, -0.30032] | -0.35080 | [-0.38300, -0.31878] | +0.864 | [+0.84, +0.88] | YES |

Constant predictor: RMSE 0.69647, MAE 0.58749, pooled ρ -0.065 [-0.11, -0.00] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

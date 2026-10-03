# Bootstrap intervals (1380 samples, 22 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.07923 | [-0.09221, -0.06703] | -0.07370 | [-0.08437, -0.06352] | +0.879 | [+0.85, +0.90] | YES |
| dinov2 | -0.05835 | [-0.07288, -0.04447] | -0.05664 | [-0.06858, -0.04507] | +0.809 | [+0.76, +0.85] | YES |
| dinov3 | -0.05920 | [-0.07291, -0.04619] | -0.05662 | [-0.06818, -0.04540] | +0.805 | [+0.76, +0.84] | YES |

Constant predictor: RMSE 0.15652, MAE 0.12382, pooled ρ -0.082 [-0.12, -0.04] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

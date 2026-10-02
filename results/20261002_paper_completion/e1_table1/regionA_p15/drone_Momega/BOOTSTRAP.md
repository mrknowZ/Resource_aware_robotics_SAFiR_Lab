# Bootstrap intervals (1437 samples, 22 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.07319 | [-0.08277, -0.06364] | -0.06623 | [-0.07190, -0.06091] | +0.854 | [+0.83, +0.87] | YES |
| dinov2 | -0.05381 | [-0.06243, -0.04499] | -0.05250 | [-0.05813, -0.04701] | +0.777 | [+0.74, +0.81] | YES |
| dinov3 | -0.05528 | [-0.06438, -0.04609] | -0.05350 | [-0.05935, -0.04774] | +0.791 | [+0.75, +0.82] | YES |

Constant predictor: RMSE 0.14102, MAE 0.10952, pooled ρ -0.041 [-0.07, +0.00] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

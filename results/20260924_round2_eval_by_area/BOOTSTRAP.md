# Bootstrap intervals (120 samples, 4 runs, 3000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | +0.00436 | [-0.00564, +0.03464] | +0.01462 | [+0.00354, +0.03183] | -0.030 | [-0.40, +0.50] | no |
| dinov2 | +0.00568 | [-0.00512, +0.03355] | +0.01843 | [+0.00697, +0.03341] | -0.132 | [-0.51, +0.35] | no |
| dinov3 | +0.01496 | [-0.00305, +0.05768] | +0.03246 | [+0.00881, +0.05822] | -0.105 | [-0.57, +0.52] | no |
| colour ridge | -0.00395 | [-0.01478, +0.00080] | -0.00518 | [-0.01627, +0.00033] | -0.099 | [-0.24, +0.18] | no |

Constant predictor: RMSE 0.14207, MAE 0.07569, pooled ρ -0.141 [-0.23, +0.22] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

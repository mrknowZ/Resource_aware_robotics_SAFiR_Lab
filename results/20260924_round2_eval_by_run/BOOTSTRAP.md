# Bootstrap intervals (120 samples, 9 runs, 3000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | +0.01645 | [-0.01225, +0.06502] | +0.02550 | [-0.00502, +0.06237] | -0.175 | [-0.45, +0.15] | no |
| dinov2 | +0.01866 | [-0.00907, +0.06575] | +0.03547 | [+0.00771, +0.06525] | -0.119 | [-0.32, +0.20] | no |
| dinov3 | +0.01461 | [-0.01011, +0.05965] | +0.03904 | [+0.01866, +0.06207] | -0.116 | [-0.36, +0.18] | no |
| colour ridge | +0.00394 | [-0.00193, +0.01449] | +0.00397 | [-0.00460, +0.01634] | -0.236 | [-0.52, +0.21] | no |

Constant predictor: RMSE 0.13509, MAE 0.07100, pooled ρ -0.144 [-0.45, +0.26] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

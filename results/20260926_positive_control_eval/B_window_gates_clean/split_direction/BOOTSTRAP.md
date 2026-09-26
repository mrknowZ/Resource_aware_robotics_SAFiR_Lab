# Bootstrap intervals (237 samples, 14 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.30805 | [-0.37834, -0.24545] | -0.27760 | [-0.32740, -0.23456] | +0.829 | [+0.79, +0.86] | YES |
| dinov2 | -0.30231 | [-0.36669, -0.24431] | -0.26007 | [-0.30603, -0.22048] | +0.852 | [+0.82, +0.88] | YES |
| dinov3 | -0.18408 | [-0.23766, -0.13475] | -0.13158 | [-0.17921, -0.08726] | +0.788 | [+0.75, +0.83] | YES |
| colour ridge | -0.05772 | [-0.08358, -0.02623] | -0.05195 | [-0.08191, -0.02077] | +0.636 | [+0.58, +0.71] | YES |

Constant predictor: RMSE 0.58466, MAE 0.47851, pooled ρ -0.097 [-0.20, +0.03] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

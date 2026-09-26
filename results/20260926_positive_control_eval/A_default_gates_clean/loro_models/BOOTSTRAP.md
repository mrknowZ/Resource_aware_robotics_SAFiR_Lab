# Bootstrap intervals (148 samples, 14 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.22419 | [-0.28109, -0.18327] | -0.23060 | [-0.27385, -0.19254] | +0.801 | [+0.73, +0.86] | YES |
| dinov2 | -0.20266 | [-0.26366, -0.15343] | -0.19965 | [-0.24687, -0.15837] | +0.803 | [+0.75, +0.85] | YES |
| dinov3 | -0.13337 | [-0.16491, -0.10323] | -0.12170 | [-0.15430, -0.08445] | +0.761 | [+0.72, +0.80] | YES |
| colour ridge | -0.08892 | [-0.12547, -0.06502] | -0.11731 | [-0.15740, -0.08453] | +0.673 | [+0.55, +0.78] | YES |

Constant predictor: RMSE 0.42873, MAE 0.36372, pooled ρ -0.172 [-0.27, +0.00] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

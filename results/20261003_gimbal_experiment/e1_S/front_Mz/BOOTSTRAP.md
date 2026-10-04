# Bootstrap intervals (1456 samples, 23 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.15130 | [-0.20347, -0.09917] | -0.22485 | [-0.26566, -0.18141] | +0.691 | [+0.62, +0.75] | YES |
| dinov2 | -0.15794 | [-0.20047, -0.11463] | -0.18549 | [-0.21999, -0.15016] | +0.681 | [+0.61, +0.75] | YES |
| dinov3 | -0.17251 | [-0.21345, -0.13262] | -0.20063 | [-0.23274, -0.16819] | +0.690 | [+0.62, +0.75] | YES |

Constant predictor: RMSE 0.70080, MAE 0.59080, pooled ρ -0.189 [-0.23, -0.14] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

# Bootstrap intervals (405 samples, 7 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.28713 | [-0.34510, -0.23900] | -0.30054 | [-0.35904, -0.25644] | +0.799 | [+0.74, +0.84] | YES |
| dinov2 | -0.16040 | [-0.20112, -0.11707] | -0.18677 | [-0.21918, -0.15139] | +0.661 | [+0.56, +0.73] | YES |
| dinov3 | -0.16308 | [-0.20187, -0.12284] | -0.18523 | [-0.22241, -0.14768] | +0.673 | [+0.58, +0.74] | YES |

Constant predictor: RMSE 0.69091, MAE 0.59364, pooled ρ -0.071 [-0.10, +0.01] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

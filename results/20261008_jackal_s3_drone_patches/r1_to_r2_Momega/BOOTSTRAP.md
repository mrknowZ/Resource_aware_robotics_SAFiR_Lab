# Bootstrap intervals (230 samples, 7 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.06806 | [-0.08126, -0.04976] | -0.06851 | [-0.08312, -0.04908] | +0.124 | [-0.31, +0.39] | no |
| dinov2 | -0.06225 | [-0.07234, -0.05006] | -0.06415 | [-0.07625, -0.04892] | +0.071 | [-0.41, +0.39] | no |
| dinov3 | -0.05736 | [-0.06605, -0.04661] | -0.05944 | [-0.07021, -0.04628] | +0.108 | [-0.27, +0.33] | no |

Constant predictor: RMSE 0.10067, MAE 0.09534, pooled ρ +nan [+nan, +nan] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

# Bootstrap intervals (482 samples, 7 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.09777 | [-0.12895, -0.06534] | -0.09550 | [-0.11529, -0.07678] | +0.867 | [+0.84, +0.89] | YES |
| dinov2 | -0.07448 | [-0.10429, -0.04191] | -0.06944 | [-0.09014, -0.04883] | +0.791 | [+0.71, +0.84] | YES |
| dinov3 | -0.07601 | [-0.10670, -0.04333] | -0.07077 | [-0.09134, -0.04992] | +0.785 | [+0.71, +0.82] | YES |

Constant predictor: RMSE 0.16539, MAE 0.13499, pooled ρ -0.048 [-0.11, +0.02] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

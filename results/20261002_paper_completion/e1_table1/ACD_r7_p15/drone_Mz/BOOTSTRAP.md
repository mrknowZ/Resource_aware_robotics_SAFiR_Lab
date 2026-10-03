# Bootstrap intervals (1380 samples, 22 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.32518 | [-0.37392, -0.27485] | -0.35099 | [-0.38627, -0.31649] | +0.840 | [+0.82, +0.86] | YES |
| dinov2 | -0.25890 | [-0.31409, -0.20346] | -0.29318 | [-0.33550, -0.25151] | +0.796 | [+0.75, +0.83] | YES |
| dinov3 | -0.26047 | [-0.31618, -0.20545] | -0.29175 | [-0.33332, -0.25073] | +0.787 | [+0.75, +0.82] | YES |

Constant predictor: RMSE 0.70829, MAE 0.59780, pooled ρ -0.039 [-0.09, -0.01] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

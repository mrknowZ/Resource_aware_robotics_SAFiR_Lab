# Bootstrap intervals (1380 samples, 22 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.40334 | [-0.45176, -0.35694] | -0.40031 | [-0.43675, -0.36568] | +0.899 | [+0.89, +0.91] | YES |
| dinov2 | -0.26612 | [-0.31821, -0.21206] | -0.27434 | [-0.31443, -0.23337] | +0.810 | [+0.76, +0.85] | YES |
| dinov3 | -0.27605 | [-0.33047, -0.21951] | -0.28714 | [-0.32784, -0.24577] | +0.808 | [+0.76, +0.85] | YES |

Constant predictor: RMSE 0.70829, MAE 0.59780, pooled ρ -0.039 [-0.09, -0.01] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

# Bootstrap intervals (1443 samples, 22 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.21754 | [-0.26323, -0.16634] | -0.25886 | [-0.29578, -0.21978] | +0.776 | [+0.73, +0.81] | YES |
| dinov2 | -0.24416 | [-0.29013, -0.19363] | -0.26797 | [-0.30400, -0.22975] | +0.788 | [+0.75, +0.82] | YES |
| dinov3 | -0.25772 | [-0.30611, -0.20726] | -0.27625 | [-0.31167, -0.23947] | +0.786 | [+0.76, +0.81] | YES |

Constant predictor: RMSE 0.70746, MAE 0.59351, pooled ρ -0.063 [-0.15, +0.02] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

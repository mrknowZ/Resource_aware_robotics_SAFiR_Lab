# Bootstrap intervals (1443 samples, 22 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.09593 | [-0.10818, -0.08397] | -0.08117 | [-0.09069, -0.07209] | +0.930 | [+0.92, +0.94] | YES |
| dinov2 | -0.05614 | [-0.06795, -0.04425] | -0.05059 | [-0.06050, -0.04090] | +0.804 | [+0.75, +0.84] | YES |
| dinov3 | -0.05881 | [-0.07146, -0.04626] | -0.05331 | [-0.06392, -0.04280] | +0.811 | [+0.76, +0.85] | YES |

Constant predictor: RMSE 0.15533, MAE 0.12235, pooled ρ -0.032 [-0.07, +0.01] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

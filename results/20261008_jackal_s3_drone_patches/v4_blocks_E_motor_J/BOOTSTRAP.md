# Bootstrap intervals (952 samples, 28 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -17.03814 | [-23.81916, -10.50364] | -16.75376 | [-23.79853, -9.74174] | +0.716 | [+0.45, +0.82] | YES |
| dinov2 | -14.82809 | [-22.15643, -7.83717] | -13.94920 | [-21.96007, -6.53437] | +0.679 | [+0.43, +0.76] | YES |
| dinov3 | -15.31496 | [-22.68246, -7.99424] | -14.06426 | [-22.18416, -6.51438] | +0.663 | [+0.40, +0.76] | YES |

Constant predictor: RMSE 50.50180, MAE 40.02481, pooled ρ -0.464 [-0.64, -0.15] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

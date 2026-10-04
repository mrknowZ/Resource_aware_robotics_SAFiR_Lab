# Bootstrap intervals (1456 samples, 23 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.29731 | [-0.33145, -0.26146] | -0.33454 | [-0.36426, -0.30598] | +0.826 | [+0.81, +0.84] | YES |
| dinov2 | -0.28417 | [-0.32323, -0.24596] | -0.30255 | [-0.33648, -0.26953] | +0.832 | [+0.80, +0.86] | YES |
| dinov3 | -0.29371 | [-0.33350, -0.25517] | -0.31021 | [-0.34438, -0.27760] | +0.828 | [+0.80, +0.85] | YES |

Constant predictor: RMSE 0.70080, MAE 0.59080, pooled ρ -0.189 [-0.23, -0.14] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

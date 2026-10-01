# Bootstrap intervals (328 samples, 8 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.25070 | [-0.30873, -0.19283] | -0.23950 | [-0.27815, -0.19907] | +0.828 | [+0.77, +0.87] | YES |
| dinov2 | -0.23912 | [-0.29787, -0.18461] | -0.22358 | [-0.26516, -0.18549] | +0.805 | [+0.74, +0.85] | YES |
| dinov3 | -0.24530 | [-0.30890, -0.17879] | -0.22212 | [-0.26278, -0.17692] | +0.834 | [+0.79, +0.87] | YES |
| colour ridge | -0.14100 | [-0.19526, -0.07334] | -0.14931 | [-0.19050, -0.10357] | +0.731 | [+0.66, +0.79] | YES |

Constant predictor: RMSE 0.61188, MAE 0.50554, pooled ρ +nan [+nan, +nan] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

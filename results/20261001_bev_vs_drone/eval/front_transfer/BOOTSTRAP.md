# Bootstrap intervals (328 samples, 8 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.21771 | [-0.26310, -0.16318] | -0.22117 | [-0.25274, -0.18255] | +0.812 | [+0.77, +0.86] | YES |
| dinov2 | -0.18741 | [-0.23072, -0.13774] | -0.19911 | [-0.23740, -0.16155] | +0.808 | [+0.75, +0.85] | YES |
| dinov3 | -0.22155 | [-0.26682, -0.16133] | -0.20128 | [-0.24059, -0.15450] | +0.829 | [+0.79, +0.86] | YES |
| colour ridge | -0.11093 | [-0.14597, -0.07098] | -0.13117 | [-0.16478, -0.09481] | +0.665 | [+0.58, +0.77] | YES |

Constant predictor: RMSE 0.61188, MAE 0.50554, pooled ρ +nan [+nan, +nan] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

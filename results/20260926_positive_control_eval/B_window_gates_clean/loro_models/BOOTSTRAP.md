# Bootstrap intervals (237 samples, 14 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.35544 | [-0.42860, -0.28971] | -0.32511 | [-0.38125, -0.27572] | +0.866 | [+0.83, +0.89] | YES |
| dinov2 | -0.33942 | [-0.40798, -0.27357] | -0.29956 | [-0.35207, -0.25206] | +0.865 | [+0.83, +0.89] | YES |
| dinov3 | -0.31424 | [-0.37933, -0.25107] | -0.26262 | [-0.31422, -0.21666] | +0.833 | [+0.79, +0.87] | YES |
| colour ridge | -0.12267 | [-0.16561, -0.08040] | -0.13137 | [-0.17215, -0.09114] | +0.665 | [+0.56, +0.76] | YES |

Constant predictor: RMSE 0.58024, MAE 0.47536, pooled ρ -0.065 [-0.19, +0.06] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

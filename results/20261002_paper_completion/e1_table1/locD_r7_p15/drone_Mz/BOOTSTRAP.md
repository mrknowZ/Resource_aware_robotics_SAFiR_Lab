# Bootstrap intervals (482 samples, 7 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.39669 | [-0.48679, -0.29297] | -0.40789 | [-0.47754, -0.33850] | +0.836 | [+0.81, +0.86] | YES |
| dinov2 | -0.33236 | [-0.42905, -0.22279] | -0.32197 | [-0.39644, -0.24552] | +0.770 | [+0.71, +0.81] | YES |
| dinov3 | -0.33928 | [-0.43582, -0.22881] | -0.32641 | [-0.39817, -0.24998] | +0.775 | [+0.72, +0.82] | YES |

Constant predictor: RMSE 0.74422, MAE 0.62759, pooled ρ -0.035 [-0.09, +0.00] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

# Bootstrap intervals (135 samples, 7 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.03441 | [-0.04710, -0.01735] | -0.02530 | [-0.03854, -0.01052] | +0.763 | [+0.66, +0.84] | YES |
| dinov2 | -0.03597 | [-0.05315, -0.01286] | -0.02345 | [-0.03466, -0.01144] | +0.772 | [+0.67, +0.84] | YES |
| dinov3 | -0.03704 | [-0.05242, -0.01663] | -0.02395 | [-0.03508, -0.01275] | +0.784 | [+0.70, +0.83] | YES |
| colour ridge | -0.00500 | [-0.02295, +0.01505] | +0.00747 | [-0.01191, +0.02486] | +0.600 | [+0.41, +0.76] | no |

Constant predictor: RMSE 0.10855, MAE 0.07722, pooled ρ +nan [+nan, +nan] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

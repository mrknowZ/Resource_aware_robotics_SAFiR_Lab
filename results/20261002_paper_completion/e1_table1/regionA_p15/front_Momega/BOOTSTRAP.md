# Bootstrap intervals (1437 samples, 22 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.08690 | [-0.09692, -0.07670] | -0.07405 | [-0.08030, -0.06753] | +0.908 | [+0.89, +0.92] | YES |
| dinov2 | -0.06014 | [-0.06750, -0.05176] | -0.05459 | [-0.06068, -0.04802] | +0.829 | [+0.80, +0.85] | YES |
| dinov3 | -0.06060 | [-0.06798, -0.05236] | -0.05544 | [-0.06118, -0.04911] | +0.833 | [+0.80, +0.85] | YES |

Constant predictor: RMSE 0.14102, MAE 0.10952, pooled ρ -0.041 [-0.07, +0.00] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

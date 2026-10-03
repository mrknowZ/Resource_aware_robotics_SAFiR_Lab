# Bootstrap intervals (1443 samples, 22 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.34814 | [-0.39560, -0.30046] | -0.36165 | [-0.39575, -0.32851] | +0.853 | [+0.83, +0.87] | YES |
| dinov2 | -0.27489 | [-0.32580, -0.22150] | -0.29808 | [-0.33465, -0.26054] | +0.805 | [+0.77, +0.83] | YES |
| dinov3 | -0.28275 | [-0.33286, -0.23193] | -0.30150 | [-0.33693, -0.26610] | +0.803 | [+0.77, +0.83] | YES |

Constant predictor: RMSE 0.70608, MAE 0.59338, pooled ρ -0.034 [-0.07, +0.02] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

# Bootstrap intervals (1437 samples, 22 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.31695 | [-0.35944, -0.27665] | -0.32206 | [-0.35259, -0.29229] | +0.834 | [+0.81, +0.86] | YES |
| dinov2 | -0.25395 | [-0.29377, -0.21705] | -0.25762 | [-0.28784, -0.22967] | +0.779 | [+0.74, +0.81] | YES |
| dinov3 | -0.26150 | [-0.30428, -0.22209] | -0.26599 | [-0.29849, -0.23633] | +0.791 | [+0.76, +0.82] | YES |

Constant predictor: RMSE 0.67582, MAE 0.55844, pooled ρ -0.051 [-0.09, -0.00] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

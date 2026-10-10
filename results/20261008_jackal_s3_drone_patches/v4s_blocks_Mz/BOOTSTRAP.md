# Bootstrap intervals (824 samples, 27 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.06543 | [-0.09966, -0.02885] | -0.05591 | [-0.08508, -0.02601] | +0.660 | [+0.45, +0.75] | YES |
| dinov2 | -0.03263 | [-0.07870, +0.02325] | -0.02612 | [-0.06653, +0.02052] | +0.482 | [+0.12, +0.70] | no |
| dinov3 | -0.02380 | [-0.07521, +0.03822] | -0.01892 | [-0.06264, +0.03206] | +0.410 | [+0.02, +0.68] | no |

Constant predictor: RMSE 0.22994, MAE 0.17815, pooled ρ -0.368 [-0.58, -0.01] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

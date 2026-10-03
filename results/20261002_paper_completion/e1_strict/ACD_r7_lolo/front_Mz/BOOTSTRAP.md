# Bootstrap intervals (1380 samples, 22 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.22241 | [-0.28879, -0.15553] | -0.27513 | [-0.32575, -0.22349] | +0.770 | [+0.71, +0.82] | YES |
| dinov2 | -0.21864 | [-0.26904, -0.16368] | -0.23134 | [-0.26962, -0.19011] | +0.763 | [+0.69, +0.82] | YES |
| dinov3 | -0.22989 | [-0.27948, -0.17565] | -0.24520 | [-0.28183, -0.20527] | +0.764 | [+0.70, +0.81] | YES |

Constant predictor: RMSE 0.71139, MAE 0.59974, pooled ρ -0.097 [-0.18, +0.01] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

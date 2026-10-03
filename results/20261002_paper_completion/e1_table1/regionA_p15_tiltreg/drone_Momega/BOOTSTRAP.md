# Bootstrap intervals (1501 samples, 22 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.08667 | [-0.09635, -0.07609] | -0.07534 | [-0.08138, -0.06921] | +0.901 | [+0.88, +0.91] | YES |
| dinov2 | -0.06206 | [-0.07027, -0.05295] | -0.05733 | [-0.06324, -0.05066] | +0.811 | [+0.79, +0.83] | YES |
| dinov3 | -0.06355 | [-0.07226, -0.05413] | -0.05961 | [-0.06586, -0.05275] | +0.818 | [+0.80, +0.84] | YES |

Constant predictor: RMSE 0.14823, MAE 0.11418, pooled ρ -0.001 [-0.04, +0.05] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

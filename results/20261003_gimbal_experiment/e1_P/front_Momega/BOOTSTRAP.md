# Bootstrap intervals (1456 samples, 23 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.08913 | [-0.09827, -0.08009] | -0.07656 | [-0.08434, -0.06910] | +0.929 | [+0.91, +0.94] | YES |
| dinov2 | -0.04577 | [-0.05487, -0.03716] | -0.04190 | [-0.05029, -0.03397] | +0.762 | [+0.71, +0.80] | YES |
| dinov3 | -0.04764 | [-0.05696, -0.03925] | -0.04414 | [-0.05232, -0.03647] | +0.770 | [+0.72, +0.81] | YES |

Constant predictor: RMSE 0.15353, MAE 0.11825, pooled ρ -0.062 [-0.11, -0.01] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

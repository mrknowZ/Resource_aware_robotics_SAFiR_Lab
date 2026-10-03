# Bootstrap intervals (493 samples, 8 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.41274 | [-0.46950, -0.34955] | -0.38630 | [-0.43144, -0.34086] | +0.908 | [+0.88, +0.93] | YES |
| dinov2 | -0.20671 | [-0.24367, -0.16383] | -0.17666 | [-0.21365, -0.14143] | +0.801 | [+0.74, +0.85] | YES |
| dinov3 | -0.24077 | [-0.28932, -0.18636] | -0.21256 | [-0.25608, -0.16807] | +0.813 | [+0.76, +0.85] | YES |

Constant predictor: RMSE 0.67569, MAE 0.55731, pooled ρ -0.038 [-0.09, +0.01] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

# Bootstrap intervals (952 samples, 28 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.02826 | [-0.03717, -0.01879] | -0.02800 | [-0.03773, -0.01758] | +0.826 | [+0.69, +0.85] | YES |
| dinov2 | -0.02735 | [-0.03708, -0.01786] | -0.02696 | [-0.03701, -0.01680] | +0.837 | [+0.70, +0.87] | YES |
| dinov3 | -0.02736 | [-0.03751, -0.01764] | -0.02657 | [-0.03678, -0.01640] | +0.837 | [+0.71, +0.87] | YES |

Constant predictor: RMSE 0.06065, MAE 0.05064, pooled ρ -0.347 [-0.65, +0.05] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

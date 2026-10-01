# Bootstrap intervals (560 samples, 14 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.33742 | [-0.37480, -0.30397] | -0.34646 | [-0.38513, -0.31214] | +0.850 | [+0.83, +0.87] | YES |
| dinov2 | -0.30720 | [-0.34201, -0.27540] | -0.31551 | [-0.35007, -0.28468] | +0.846 | [+0.82, +0.87] | YES |
| dinov3 | -0.33215 | [-0.37373, -0.29476] | -0.31997 | [-0.36259, -0.28342] | +0.851 | [+0.83, +0.87] | YES |
| colour ridge | -0.19194 | [-0.21831, -0.16852] | -0.22142 | [-0.24467, -0.19789] | +0.740 | [+0.68, +0.79] | YES |

Constant predictor: RMSE 0.69367, MAE 0.57415, pooled ρ -0.067 [-0.17, +0.03] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

# Bootstrap intervals (1456 samples, 23 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.10469 | [-0.11778, -0.09215] | -0.08703 | [-0.09579, -0.07832] | +0.959 | [+0.95, +0.97] | YES |
| dinov2 | -0.07272 | [-0.08297, -0.06144] | -0.06296 | [-0.07181, -0.05386] | +0.879 | [+0.85, +0.90] | YES |
| dinov3 | -0.07280 | [-0.08330, -0.06140] | -0.06315 | [-0.07196, -0.05427] | +0.877 | [+0.85, +0.90] | YES |

Constant predictor: RMSE 0.15353, MAE 0.11825, pooled ρ -0.062 [-0.11, -0.01] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

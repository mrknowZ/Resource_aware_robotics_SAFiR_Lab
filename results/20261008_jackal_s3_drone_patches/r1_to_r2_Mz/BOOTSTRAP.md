# Bootstrap intervals (230 samples, 7 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | +0.01677 | [-0.00499, +0.03804] | +0.01876 | [-0.00183, +0.03580] | -0.053 | [-0.31, +0.18] | no |
| dinov2 | +0.01467 | [-0.00931, +0.04447] | +0.01672 | [-0.00427, +0.04008] | -0.044 | [-0.30, +0.18] | no |
| dinov3 | +0.01990 | [+0.00300, +0.04039] | +0.01915 | [+0.00222, +0.03744] | -0.111 | [-0.30, +0.09] | no |

Constant predictor: RMSE 0.17206, MAE 0.13944, pooled ρ +nan [+nan, +nan] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

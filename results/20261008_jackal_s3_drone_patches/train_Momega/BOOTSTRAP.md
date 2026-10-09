# Bootstrap intervals (768 samples, 29 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.01966 | [-0.02985, -0.00862] | -0.01448 | [-0.02032, -0.00846] | +0.796 | [+0.66, +0.85] | YES |
| dinov2 | -0.01483 | [-0.02495, -0.00328] | -0.00903 | [-0.01482, -0.00327] | +0.710 | [+0.53, +0.79] | YES |
| dinov3 | -0.01358 | [-0.02382, -0.00192] | -0.00739 | [-0.01307, -0.00170] | +0.691 | [+0.52, +0.77] | YES |

Constant predictor: RMSE 0.04361, MAE 0.02845, pooled ρ -0.334 [-0.55, -0.03] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

# Bootstrap intervals (888 samples, 22 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.06494 | [-0.07186, -0.05807] | -0.06089 | [-0.06615, -0.05567] | +0.874 | [+0.85, +0.89] | YES |
| dinov2 | -0.06139 | [-0.06984, -0.05303] | -0.05524 | [-0.06132, -0.04922] | +0.837 | [+0.82, +0.85] | YES |
| dinov3 | -0.06169 | [-0.07063, -0.05333] | -0.05577 | [-0.06260, -0.04947] | +0.842 | [+0.81, +0.87] | YES |

Constant predictor: RMSE 0.13172, MAE 0.10310, pooled ρ -0.002 [-0.08, +0.06] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

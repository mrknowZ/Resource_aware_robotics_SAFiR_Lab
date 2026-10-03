# Bootstrap intervals (405 samples, 7 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.33894 | [-0.40223, -0.27615] | -0.33576 | [-0.37827, -0.29249] | +0.860 | [+0.82, +0.89] | YES |
| dinov2 | -0.14539 | [-0.19549, -0.09925] | -0.14371 | [-0.17712, -0.11062] | +0.660 | [+0.55, +0.76] | YES |
| dinov3 | -0.16123 | [-0.21682, -0.11128] | -0.16924 | [-0.20566, -0.13363] | +0.670 | [+0.56, +0.77] | YES |

Constant predictor: RMSE 0.69091, MAE 0.59364, pooled ρ -0.071 [-0.10, +0.01] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

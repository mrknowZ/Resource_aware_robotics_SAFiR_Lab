# Bootstrap intervals (135 samples, 7 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.16069 | [-0.23944, -0.05933] | -0.13719 | [-0.20990, -0.05751] | +0.754 | [+0.68, +0.82] | YES |
| dinov2 | -0.18690 | [-0.26883, -0.07948] | -0.14836 | [-0.21702, -0.07998] | +0.809 | [+0.73, +0.87] | YES |
| dinov3 | -0.19880 | [-0.27761, -0.10162] | -0.14694 | [-0.21253, -0.08286] | +0.808 | [+0.74, +0.86] | YES |
| colour ridge | +0.05723 | [-0.07093, +0.18225] | +0.07546 | [-0.04781, +0.19905] | +0.581 | [+0.39, +0.74] | no |

Constant predictor: RMSE 0.53266, MAE 0.40941, pooled ρ +nan [+nan, +nan] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

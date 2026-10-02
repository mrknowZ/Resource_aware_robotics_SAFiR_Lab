# Bootstrap intervals (888 samples, 22 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.06531 | [-0.07123, -0.05937] | -0.06190 | [-0.06734, -0.05653] | +0.894 | [+0.88, +0.91] | YES |
| dinov2 | -0.05827 | [-0.06548, -0.05103] | -0.05361 | [-0.05958, -0.04742] | +0.857 | [+0.83, +0.88] | YES |
| dinov3 | -0.06215 | [-0.06986, -0.05419] | -0.05702 | [-0.06358, -0.05052] | +0.865 | [+0.84, +0.89] | YES |

Constant predictor: RMSE 0.13172, MAE 0.10310, pooled ρ -0.002 [-0.08, +0.06] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

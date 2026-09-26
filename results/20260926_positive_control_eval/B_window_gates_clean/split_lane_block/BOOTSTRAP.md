# Bootstrap intervals (187 samples, 11 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.30849 | [-0.37188, -0.25620] | -0.27813 | [-0.33055, -0.23669] | +0.848 | [+0.80, +0.89] | YES |
| dinov2 | -0.28203 | [-0.34667, -0.22757] | -0.24088 | [-0.29410, -0.19691] | +0.860 | [+0.84, +0.88] | YES |
| dinov3 | -0.13407 | [-0.16841, -0.09874] | -0.10104 | [-0.12779, -0.07631] | +0.803 | [+0.76, +0.85] | YES |
| colour ridge | -0.05786 | [-0.08312, -0.03341] | -0.05763 | [-0.08777, -0.02812] | +0.501 | [+0.33, +0.69] | YES |

Constant predictor: RMSE 0.56912, MAE 0.46679, pooled ρ -0.151 [-0.22, +0.06] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

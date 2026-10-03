# Bootstrap intervals (1443 samples, 22 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.04285 | [-0.05840, -0.02800] | -0.04049 | [-0.05333, -0.02752] | +0.698 | [+0.63, +0.77] | YES |
| dinov2 | -0.04025 | [-0.05270, -0.02707] | -0.03539 | [-0.04557, -0.02472] | +0.667 | [+0.58, +0.76] | YES |
| dinov3 | -0.04429 | [-0.05691, -0.03136] | -0.03898 | [-0.04939, -0.02824] | +0.688 | [+0.62, +0.76] | YES |

Constant predictor: RMSE 0.15823, MAE 0.12457, pooled ρ -0.255 [-0.31, -0.17] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

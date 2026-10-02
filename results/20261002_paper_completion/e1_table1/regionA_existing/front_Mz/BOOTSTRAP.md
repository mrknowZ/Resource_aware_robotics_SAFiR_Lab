# Bootstrap intervals (888 samples, 22 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.32477 | [-0.35844, -0.29003] | -0.32112 | [-0.35405, -0.28955] | +0.868 | [+0.85, +0.88] | YES |
| dinov2 | -0.28878 | [-0.32534, -0.25319] | -0.27545 | [-0.30726, -0.24490] | +0.851 | [+0.83, +0.87] | YES |
| dinov3 | -0.31428 | [-0.35593, -0.27436] | -0.29692 | [-0.33219, -0.26279] | +0.862 | [+0.84, +0.88] | YES |

Constant predictor: RMSE 0.66485, MAE 0.54994, pooled ρ -0.024 [-0.09, +0.04] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

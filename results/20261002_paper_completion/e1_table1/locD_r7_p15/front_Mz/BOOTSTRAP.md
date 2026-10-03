# Bootstrap intervals (482 samples, 7 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.53001 | [-0.59839, -0.46645] | -0.48863 | [-0.54838, -0.43282] | +0.907 | [+0.89, +0.92] | YES |
| dinov2 | -0.35024 | [-0.40598, -0.29155] | -0.31565 | [-0.36284, -0.26972] | +0.855 | [+0.83, +0.87] | YES |
| dinov3 | -0.37134 | [-0.43793, -0.30599] | -0.33698 | [-0.39407, -0.28365] | +0.862 | [+0.84, +0.88] | YES |

Constant predictor: RMSE 0.74422, MAE 0.62759, pooled ρ -0.035 [-0.09, +0.00] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

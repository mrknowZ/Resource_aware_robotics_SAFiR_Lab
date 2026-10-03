# Bootstrap intervals (405 samples, 7 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.07758 | [-0.09314, -0.06436] | -0.06600 | [-0.07252, -0.05964] | +0.877 | [+0.84, +0.91] | YES |
| dinov2 | -0.02887 | [-0.03702, -0.02139] | -0.02495 | [-0.02988, -0.01941] | +0.645 | [+0.53, +0.75] | YES |
| dinov3 | -0.03279 | [-0.04279, -0.02383] | -0.02859 | [-0.03635, -0.02040] | +0.666 | [+0.55, +0.76] | YES |

Constant predictor: RMSE 0.15054, MAE 0.11823, pooled ρ -0.094 [-0.12, -0.02] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

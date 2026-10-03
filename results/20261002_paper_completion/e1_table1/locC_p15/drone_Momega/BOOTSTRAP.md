# Bootstrap intervals (405 samples, 7 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.06633 | [-0.07350, -0.05783] | -0.05669 | [-0.06262, -0.05109] | +0.811 | [+0.76, +0.85] | YES |
| dinov2 | -0.03171 | [-0.04707, -0.01652] | -0.02972 | [-0.04211, -0.01678] | +0.639 | [+0.52, +0.73] | YES |
| dinov3 | -0.03315 | [-0.04712, -0.01875] | -0.03018 | [-0.04141, -0.01792] | +0.655 | [+0.55, +0.74] | YES |

Constant predictor: RMSE 0.15054, MAE 0.11823, pooled ρ -0.094 [-0.12, -0.02] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

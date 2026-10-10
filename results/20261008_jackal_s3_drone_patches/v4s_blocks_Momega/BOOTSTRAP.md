# Bootstrap intervals (824 samples, 27 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.02952 | [-0.04071, -0.01796] | -0.02767 | [-0.03898, -0.01689] | +0.801 | [+0.58, +0.88] | YES |
| dinov2 | -0.00944 | [-0.02780, +0.00839] | -0.01163 | [-0.02701, +0.00392] | +0.638 | [+0.31, +0.80] | no |
| dinov3 | -0.03015 | [-0.04024, -0.02001] | -0.02720 | [-0.03745, -0.01747] | +0.828 | [+0.66, +0.87] | YES |

Constant predictor: RMSE 0.05908, MAE 0.04839, pooled ρ -0.415 [-0.74, +0.06] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

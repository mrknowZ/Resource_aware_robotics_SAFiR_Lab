# Bootstrap intervals (1501 samples, 22 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.09763 | [-0.10781, -0.08751] | -0.08111 | [-0.08704, -0.07480] | +0.927 | [+0.92, +0.94] | YES |
| dinov2 | -0.06473 | [-0.07313, -0.05476] | -0.05807 | [-0.06431, -0.05078] | +0.836 | [+0.81, +0.85] | YES |
| dinov3 | -0.06443 | [-0.07277, -0.05491] | -0.05786 | [-0.06407, -0.05062] | +0.838 | [+0.81, +0.86] | YES |

Constant predictor: RMSE 0.14823, MAE 0.11418, pooled ρ -0.001 [-0.04, +0.05] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

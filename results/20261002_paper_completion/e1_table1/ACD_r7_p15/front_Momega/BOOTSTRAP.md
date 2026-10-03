# Bootstrap intervals (1380 samples, 22 runs, 5000 cluster-by-run resamples)

| Model | RMSE − constant | 95% CI | MAE − constant | 95% CI | pooled ρ | 95% CI | learned? |
|---|---|---|---|---|---|---|---|
| resnet18 | -0.09556 | [-0.10853, -0.08359] | -0.08259 | [-0.09319, -0.07266] | +0.936 | [+0.92, +0.95] | YES |
| dinov2 | -0.05717 | [-0.06908, -0.04527] | -0.05249 | [-0.06266, -0.04278] | +0.810 | [+0.76, +0.85] | YES |
| dinov3 | -0.05981 | [-0.07243, -0.04754] | -0.05494 | [-0.06552, -0.04452] | +0.816 | [+0.77, +0.85] | YES |

Constant predictor: RMSE 0.15652, MAE 0.12382, pooled ρ -0.082 [-0.12, -0.04] -- nonzero by construction under leave-one-run-out; read model ρ against it.

'learned?' = RMSE CI entirely below the constant AND ρ CI excludes zero.

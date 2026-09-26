# Linear-probe diagnostic: 20260926_positive_control_transfer_wingates_clean (135 test samples, transfer_folds.json)

Frozen pooled features, standardised on the training runs, ridge penalty chosen on the validation runs; cluster bootstrap by run, 5000 resamples. DIAGNOSTIC, not the H5 protocol.

| probe | RMSE | RMSE − const [95% CI] | MAE − const [95% CI] | feature mean L2 norm | mean per-dim sd |
|---|---|---|---|---|---|
| probe_resnet18 | 0.3614 | -0.1713 [-0.2666, -0.0472] | -0.1372 [-0.2211, -0.0475] | 17.64 | 0.268 |
| probe_dinov2 | 0.3348 | -0.1978 [-0.2821, -0.0920] | -0.1538 [-0.2200, -0.0830] | 37.44 | 0.841 |
| probe_dinov3 | 0.3386 | -0.1940 [-0.2729, -0.0948] | -0.1496 [-0.2170, -0.0799] | 7.10 | 0.136 |
| constant | 0.5327 | — | — | | |

## Per surface: RMSE − constant [95% CI]; mean prediction

| surface | n | mean Mz | probe_resnet18 | probe_dinov2 | probe_dinov3 |
|---|---|---|---|---|---|
| smooth | 22 | 0.005 | -0.321 [-0.358, -0.287]; pred 0.075 | -0.312 [-0.394, -0.233]; pred 0.143 | -0.311 [-0.371, -0.257]; pred 0.160 |
| fine_gravel | 40 | 0.719 | +0.010 [-0.131, +0.161]; pred 0.878 | -0.018 [-0.122, +0.086]; pred 0.748 | -0.011 [-0.104, +0.104]; pred 0.798 |
| coarse_rock | 21 | 1.423 | -0.434 [-0.581, -0.156]; pred 1.224 | -0.487 [-0.688, -0.164]; pred 1.303 | -0.475 [-0.624, -0.197]; pred 1.227 |
| boundary | 52 | 0.466 | -0.037 [-0.099, +0.038]; pred 0.546 | -0.056 [-0.122, +0.009]; pred 0.537 | -0.059 [-0.102, -0.007]; pred 0.547 |

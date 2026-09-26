# Linear-probe diagnostic: 20260926_positive_control_wingates_clean (187 test samples, lane_block_folds.json)

Frozen pooled features, standardised on the training runs, ridge penalty chosen on the validation runs; cluster bootstrap by run, 5000 resamples. DIAGNOSTIC, not the H5 protocol.

| probe | RMSE | RMSE − const [95% CI] | MAE − const [95% CI] | feature mean L2 norm | mean per-dim sd |
|---|---|---|---|---|---|
| probe_resnet18 | 0.3021 | -0.2670 [-0.3324, -0.2142] | -0.2329 [-0.2863, -0.1910] | 17.60 | 0.266 |
| probe_dinov2 | 0.2948 | -0.2743 [-0.3421, -0.2219] | -0.2473 [-0.3046, -0.2029] | 37.42 | 0.835 |
| probe_dinov3 | 0.3502 | -0.2189 [-0.2813, -0.1708] | -0.1958 [-0.2524, -0.1495] | 7.08 | 0.136 |
| constant | 0.5691 | — | — | | |

## Per surface: RMSE − constant [95% CI]; mean prediction

| surface | n | mean Mz | probe_resnet18 | probe_dinov2 | probe_dinov3 |
|---|---|---|---|---|---|
| smooth | 57 | 0.015 | -0.292 [-0.343, -0.241]; pred 0.158 | -0.359 [-0.412, -0.301]; pred 0.151 | -0.273 [-0.334, -0.205]; pred 0.224 |
| fine_gravel | 39 | 0.730 | -0.059 [-0.124, +0.021]; pred 0.692 | -0.020 [-0.098, +0.075]; pred 0.756 | -0.016 [-0.091, +0.072]; pred 0.773 |
| coarse_rock | 20 | 1.624 | -0.695 [-0.812, -0.517]; pred 1.491 | -0.697 [-0.780, -0.585]; pred 1.376 | -0.525 [-0.668, -0.384]; pred 1.321 |
| boundary | 71 | 0.471 | -0.133 [-0.164, -0.093]; pred 0.459 | -0.133 [-0.172, -0.090]; pred 0.515 | -0.115 [-0.153, -0.070]; pred 0.531 |

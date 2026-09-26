# Linear-probe diagnostic: 20260926_positive_control_wingates_clean (237 test samples, LORO)

Frozen pooled features, standardised on the training runs, ridge penalty chosen on the validation runs; cluster bootstrap by run, 5000 resamples. DIAGNOSTIC, not the H5 protocol.

| probe | RMSE | RMSE − const [95% CI] | MAE − const [95% CI] | feature mean L2 norm | mean per-dim sd |
|---|---|---|---|---|---|
| probe_resnet18 | 0.2529 | -0.3274 [-0.3940, -0.2669] | -0.2926 [-0.3453, -0.2472] | 17.60 | 0.266 |
| probe_dinov2 | 0.2602 | -0.3200 [-0.3864, -0.2567] | -0.2913 [-0.3442, -0.2443] | 37.42 | 0.835 |
| probe_dinov3 | 0.2598 | -0.3204 [-0.3930, -0.2521] | -0.2842 [-0.3418, -0.2332] | 7.08 | 0.136 |
| constant | 0.5802 | — | — | | |

## Per surface: RMSE − constant [95% CI]; mean prediction

| surface | n | mean Mz | probe_resnet18 | probe_dinov2 | probe_dinov3 |
|---|---|---|---|---|---|
| smooth | 72 | 0.016 | -0.340 [-0.356, -0.325]; pred 0.121 | -0.373 [-0.398, -0.351]; pred 0.082 | -0.342 [-0.366, -0.320]; pred 0.110 |
| fine_gravel | 48 | 0.695 | -0.068 [-0.142, +0.001]; pred 0.684 | -0.008 [-0.093, +0.080]; pred 0.719 | -0.025 [-0.092, +0.043]; pred 0.699 |
| coarse_rock | 27 | 1.653 | -0.847 [-0.922, -0.756]; pred 1.540 | -0.839 [-0.922, -0.758]; pred 1.466 | -0.841 [-0.918, -0.735]; pred 1.450 |
| boundary | 90 | 0.481 | -0.175 [-0.214, -0.130]; pred 0.446 | -0.171 [-0.229, -0.109]; pred 0.478 | -0.176 [-0.229, -0.122]; pred 0.451 |

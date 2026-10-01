# Drone vs front camera (BEV), identical samples — drone_loro / front_loro

Subset: drone frame error <= 1.0 m (456 of 560 samples). 456 samples, 14 runs, 5000 cluster-by-run resamples (paired). Constant RMSE 0.699. Difference = RMSE_front − RMSE_drone (> 0: drone better).

| Model | RMSE drone | RMSE front | front − drone [95 % CI] | drone improvement | verdict |
|---|---|---|---|---|---|
| resnet18 | 0.359 | 0.332 | -0.028 [-0.041, -0.014] | -8.4 % | front better |
| dinov2 | 0.370 | 0.365 | -0.004 [-0.032, +0.023] | -1.2 % | no reliable difference |
| dinov3 | 0.367 | 0.345 | -0.022 [-0.050, +0.003] | -6.4 % | no reliable difference |
| colour ridge | 0.541 | 0.503 | -0.039 [-0.101, +0.017] | -7.7 % | no reliable difference |

Per surface (same resamples, restricted to the surface):

| Surface | n | Model | RMSE drone | RMSE front | front − drone [95 % CI] |
|---|---|---|---|---|---|
| boundary | 167 | resnet18 | 0.315 | 0.263 | -0.052 [-0.084, -0.025] |
| boundary | 167 | dinov2 | 0.331 | 0.307 | -0.025 [-0.083, +0.034] |
| boundary | 167 | dinov3 | 0.347 | 0.293 | -0.054 [-0.087, -0.022] |
| boundary | 167 | colour ridge | 0.484 | 0.483 | -0.001 [-0.110, +0.083] |
| coarse_rock | 75 | resnet18 | 0.663 | 0.628 | -0.034 [-0.073, +0.014] |
| coarse_rock | 75 | dinov2 | 0.659 | 0.665 | +0.006 [-0.057, +0.060] |
| coarse_rock | 75 | dinov3 | 0.615 | 0.605 | -0.010 [-0.062, +0.040] |
| coarse_rock | 75 | colour ridge | 0.954 | 0.861 | -0.093 [-0.219, +0.023] |
| fine_gravel | 103 | resnet18 | 0.294 | 0.290 | -0.004 [-0.034, +0.032] |
| fine_gravel | 103 | dinov2 | 0.317 | 0.330 | +0.014 [-0.029, +0.056] |
| fine_gravel | 103 | dinov3 | 0.316 | 0.326 | +0.010 [-0.043, +0.055] |
| fine_gravel | 103 | colour ridge | 0.278 | 0.365 | +0.087 [-0.001, +0.193] |
| smooth | 111 | resnet18 | 0.072 | 0.057 | -0.015 [-0.029, +0.005] |
| smooth | 111 | dinov2 | 0.100 | 0.086 | -0.014 [-0.033, +0.003] |
| smooth | 111 | dinov3 | 0.157 | 0.119 | -0.038 [-0.088, +0.008] |
| smooth | 111 | colour ridge | 0.405 | 0.251 | -0.154 [-0.254, -0.044] |

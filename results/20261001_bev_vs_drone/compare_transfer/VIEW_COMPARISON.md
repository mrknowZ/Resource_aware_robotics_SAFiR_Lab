# Drone vs front camera (BEV), identical samples — drone_transfer / front_transfer

Subset: all samples. 328 samples, 8 runs, 5000 cluster-by-run resamples (paired). Constant RMSE 0.612. Difference = RMSE_front − RMSE_drone (> 0: drone better).

| Model | RMSE drone | RMSE front | front − drone [95 % CI] | drone improvement | verdict |
|---|---|---|---|---|---|
| resnet18 | 0.361 | 0.394 | +0.033 [-0.008, +0.076] | +8.4 % | no reliable difference |
| dinov2 | 0.373 | 0.424 | +0.052 [-0.009, +0.114] | +12.2 % | no reliable difference |
| dinov3 | 0.367 | 0.390 | +0.024 [-0.016, +0.066] | +6.1 % | no reliable difference |
| colour ridge | 0.471 | 0.501 | +0.030 [-0.010, +0.070] | +6.0 % | no reliable difference |

Per surface (same resamples, restricted to the surface):

| Surface | n | Model | RMSE drone | RMSE front | front − drone [95 % CI] |
|---|---|---|---|---|---|
| boundary | 134 | resnet18 | 0.368 | 0.419 | +0.051 [+0.024, +0.090] |
| boundary | 134 | dinov2 | 0.372 | 0.409 | +0.038 [-0.032, +0.107] |
| boundary | 134 | dinov3 | 0.346 | 0.385 | +0.040 [-0.003, +0.087] |
| boundary | 134 | colour ridge | 0.533 | 0.544 | +0.011 [-0.065, +0.084] |
| coarse_rock | 49 | resnet18 | 0.517 | 0.563 | +0.046 [-0.009, +0.115] |
| coarse_rock | 49 | dinov2 | 0.530 | 0.540 | +0.011 [-0.047, +0.063] |
| coarse_rock | 49 | dinov3 | 0.536 | 0.554 | +0.018 [-0.074, +0.118] |
| coarse_rock | 49 | colour ridge | 0.550 | 0.717 | +0.167 [+0.035, +0.251] |
| fine_gravel | 89 | resnet18 | 0.354 | 0.361 | +0.008 [-0.075, +0.072] |
| fine_gravel | 89 | dinov2 | 0.378 | 0.497 | +0.120 [-0.023, +0.272] |
| fine_gravel | 89 | dinov3 | 0.377 | 0.389 | +0.012 [-0.095, +0.124] |
| fine_gravel | 89 | colour ridge | 0.430 | 0.417 | -0.013 [-0.134, +0.106] |
| smooth | 56 | resnet18 | 0.090 | 0.078 | -0.011 [-0.056, +0.021] |
| smooth | 56 | dinov2 | 0.103 | 0.074 | -0.029 [-0.052, -0.012] |
| smooth | 56 | dinov3 | 0.156 | 0.167 | +0.011 [+0.000, +0.024] |
| smooth | 56 | colour ridge | 0.245 | 0.190 | -0.055 [-0.129, +0.001] |

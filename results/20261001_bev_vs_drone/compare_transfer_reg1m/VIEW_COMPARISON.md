# Drone vs front camera (BEV), identical samples — drone_transfer / front_transfer

Subset: drone frame error <= 1.0 m (270 of 328 samples). 270 samples, 8 runs, 5000 cluster-by-run resamples (paired). Constant RMSE 0.612. Difference = RMSE_front − RMSE_drone (> 0: drone better).

| Model | RMSE drone | RMSE front | front − drone [95 % CI] | drone improvement | verdict |
|---|---|---|---|---|---|
| resnet18 | 0.355 | 0.402 | +0.047 [+0.015, +0.090] | +11.6 % | drone better |
| dinov2 | 0.360 | 0.440 | +0.080 [+0.016, +0.149] | +18.1 % | drone better |
| dinov3 | 0.361 | 0.398 | +0.037 [-0.004, +0.085] | +9.2 % | no reliable difference |
| colour ridge | 0.470 | 0.510 | +0.040 [-0.013, +0.087] | +7.8 % | no reliable difference |

Per surface (same resamples, restricted to the surface):

| Surface | n | Model | RMSE drone | RMSE front | front − drone [95 % CI] |
|---|---|---|---|---|---|
| boundary | 96 | resnet18 | 0.386 | 0.449 | +0.063 [+0.016, +0.125] |
| boundary | 96 | dinov2 | 0.372 | 0.447 | +0.076 [-0.026, +0.188] |
| boundary | 96 | dinov3 | 0.356 | 0.406 | +0.050 [-0.002, +0.120] |
| boundary | 96 | colour ridge | 0.562 | 0.588 | +0.026 [-0.086, +0.116] |
| coarse_rock | 42 | resnet18 | 0.537 | 0.574 | +0.037 [-0.019, +0.104] |
| coarse_rock | 42 | dinov2 | 0.544 | 0.543 | -0.001 [-0.056, +0.053] |
| coarse_rock | 42 | dinov3 | 0.555 | 0.562 | +0.007 [-0.083, +0.123] |
| coarse_rock | 42 | colour ridge | 0.542 | 0.720 | +0.178 [+0.062, +0.255] |
| fine_gravel | 78 | resnet18 | 0.305 | 0.361 | +0.055 [+0.021, +0.094] |
| fine_gravel | 78 | dinov2 | 0.336 | 0.511 | +0.176 [+0.047, +0.310] |
| fine_gravel | 78 | dinov3 | 0.336 | 0.395 | +0.058 [-0.027, +0.152] |
| fine_gravel | 78 | colour ridge | 0.418 | 0.411 | -0.008 [-0.115, +0.100] |
| smooth | 54 | resnet18 | 0.091 | 0.078 | -0.013 [-0.058, +0.020] |
| smooth | 54 | dinov2 | 0.104 | 0.074 | -0.030 [-0.053, -0.012] |
| smooth | 54 | dinov3 | 0.156 | 0.167 | +0.011 [-0.001, +0.024] |
| smooth | 54 | colour ridge | 0.249 | 0.192 | -0.057 [-0.132, +0.000] |

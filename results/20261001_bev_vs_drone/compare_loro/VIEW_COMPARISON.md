# Drone vs front camera (BEV), identical samples — drone_loro / front_loro

Subset: all samples. 560 samples, 14 runs, 5000 cluster-by-run resamples (paired). Constant RMSE 0.694. Difference = RMSE_front − RMSE_drone (> 0: drone better).

| Model | RMSE drone | RMSE front | front − drone [95 % CI] | drone improvement | verdict |
|---|---|---|---|---|---|
| resnet18 | 0.409 | 0.356 | -0.052 [-0.071, -0.034] | -14.7 % | front better |
| dinov2 | 0.411 | 0.386 | -0.025 [-0.061, +0.015] | -6.4 % | no reliable difference |
| dinov3 | 0.408 | 0.362 | -0.047 [-0.077, -0.017] | -13.0 % | front better |
| colour ridge | 0.560 | 0.502 | -0.059 [-0.107, -0.017] | -11.7 % | front better |

Per surface (same resamples, restricted to the surface):

| Surface | n | Model | RMSE drone | RMSE front | front − drone [95 % CI] |
|---|---|---|---|---|---|
| boundary | 226 | resnet18 | 0.454 | 0.344 | -0.110 [-0.171, -0.048] |
| boundary | 226 | dinov2 | 0.448 | 0.372 | -0.077 [-0.145, -0.000] |
| boundary | 226 | dinov3 | 0.460 | 0.343 | -0.116 [-0.176, -0.053] |
| boundary | 226 | colour ridge | 0.567 | 0.514 | -0.054 [-0.127, +0.015] |
| coarse_rock | 89 | resnet18 | 0.638 | 0.614 | -0.024 [-0.061, +0.019] |
| coarse_rock | 89 | dinov2 | 0.637 | 0.658 | +0.021 [-0.041, +0.080] |
| coarse_rock | 89 | dinov3 | 0.591 | 0.603 | +0.013 [-0.045, +0.072] |
| coarse_rock | 89 | colour ridge | 0.908 | 0.816 | -0.092 [-0.205, +0.018] |
| fine_gravel | 115 | resnet18 | 0.295 | 0.301 | +0.006 [-0.024, +0.036] |
| fine_gravel | 115 | dinov2 | 0.319 | 0.335 | +0.016 [-0.028, +0.057] |
| fine_gravel | 115 | dinov3 | 0.318 | 0.328 | +0.010 [-0.037, +0.050] |
| fine_gravel | 115 | colour ridge | 0.277 | 0.359 | +0.082 [+0.001, +0.182] |
| smooth | 130 | resnet18 | 0.073 | 0.058 | -0.015 [-0.030, +0.004] |
| smooth | 130 | dinov2 | 0.104 | 0.086 | -0.018 [-0.035, -0.000] |
| smooth | 130 | dinov3 | 0.154 | 0.119 | -0.035 [-0.082, +0.008] |
| smooth | 130 | colour ridge | 0.401 | 0.236 | -0.165 [-0.258, -0.064] |

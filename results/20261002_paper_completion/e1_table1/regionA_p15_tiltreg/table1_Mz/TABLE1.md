# Table I (paper protocol) Region A, tilt-registered drone, protocol (P)

UAV = drone, UGV = front. Cluster bootstrap by run (5000 resamples, paired across views). Δ = RMSE_UGV − RMSE_UAV (> 0: UAV better); paper figure = 100·Δ/RMSE_UGV. "works" = RMSE − constant CI below 0.

## Mz  (1501 samples, 22 runs, label sd 0.695)

| model | row | n | const | RMSE UAV (−const [CI]) | RMSE UGV (−const [CI]) | UGV − UAV [CI] | 100·(UGV−UAV)/UGV [CI] | verdict |
|---|---|---|---|---|---|---|---|---|
| resnet18 | surface: boundary | 557 | 0.617 | 0.340 (-0.277 [-0.327, -0.229]) | 0.237 (-0.380 [-0.430, -0.334]) | -0.103 [-0.146, -0.057] | -43.5 % [-68.0, -22.7] | UGV better |
| resnet18 | surface: coarse_rock | 269 | 1.143 | 0.460 (-0.682 [-0.794, -0.561]) | 0.442 (-0.701 [-0.819, -0.575]) | -0.019 [-0.057, +0.022] | -4.2 % [-13.4, +4.9] | no reliable difference |
| resnet18 | surface: fine_gravel | 352 | 0.348 | 0.268 (-0.080 [-0.115, -0.045]) | 0.265 (-0.084 [-0.102, -0.063]) | -0.004 [-0.030, +0.021] | -1.4 % [-12.5, +7.4] | no reliable difference |
| resnet18 | surface: smooth | 323 | 0.605 | 0.062 (-0.543 [-0.567, -0.515]) | 0.032 (-0.573 [-0.580, -0.565]) | -0.030 [-0.053, -0.008] | -94.1 % [-155.9, -23.9] | UGV better |
| resnet18 | location: A | 1501 | 0.695 | 0.314 (-0.381 [-0.424, -0.334]) | 0.269 (-0.426 [-0.467, -0.381]) | -0.045 [-0.065, -0.023] | -16.7 % [-25.7, -8.3] | UGV better |
| resnet18 | whole | 1501 | 0.695 | 0.314 (-0.381 [-0.424, -0.334]) | 0.269 (-0.426 [-0.467, -0.381]) | -0.045 [-0.065, -0.023] | -16.7 % [-25.7, -8.3] | UGV better |
| dinov2 | surface: boundary | 557 | 0.617 | 0.435 (-0.182 [-0.236, -0.132]) | 0.377 (-0.241 [-0.300, -0.181]) | -0.058 [-0.120, +0.008] | -15.5 % [-35.3, +1.9] | no reliable difference |
| dinov2 | surface: coarse_rock | 269 | 1.143 | 0.589 (-0.553 [-0.650, -0.438]) | 0.617 (-0.525 [-0.627, -0.404]) | +0.028 [+0.001, +0.055] | +4.6 % [+0.1, +9.4] | UAV better |
| dinov2 | surface: fine_gravel | 352 | 0.348 | 0.324 (-0.025 [-0.048, -0.003]) | 0.341 (-0.007 [-0.046, +0.035] ✗) | +0.017 [-0.017, +0.052] | +5.1 % [-5.0, +15.5] | no reliable difference |
| dinov2 | surface: smooth | 323 | 0.605 | 0.104 (-0.501 [-0.524, -0.470]) | 0.118 (-0.487 [-0.504, -0.469]) | +0.014 [-0.008, +0.037] | +12.0 % [-6.5, +30.0] | no reliable difference |
| dinov2 | location: A | 1501 | 0.695 | 0.399 (-0.295 [-0.332, -0.256]) | 0.389 (-0.306 [-0.344, -0.263]) | -0.010 [-0.034, +0.017] | -2.6 % [-8.9, +4.2] | no reliable difference |
| dinov2 | whole | 1501 | 0.695 | 0.399 (-0.295 [-0.332, -0.256]) | 0.389 (-0.306 [-0.344, -0.263]) | -0.010 [-0.034, +0.017] | -2.6 % [-8.9, +4.2] | no reliable difference |
| dinov3 | surface: boundary | 557 | 0.617 | 0.429 (-0.188 [-0.244, -0.138]) | 0.378 (-0.239 [-0.292, -0.188]) | -0.051 [-0.107, +0.008] | -13.5 % [-31.9, +2.0] | no reliable difference |
| dinov3 | surface: coarse_rock | 269 | 1.143 | 0.595 (-0.548 [-0.648, -0.430]) | 0.614 (-0.528 [-0.636, -0.403]) | +0.019 [-0.006, +0.044] | +3.2 % [-0.8, +7.2] | no reliable difference |
| dinov3 | surface: fine_gravel | 352 | 0.348 | 0.315 (-0.033 [-0.058, -0.010]) | 0.337 (-0.012 [-0.045, +0.023] ✗) | +0.022 [-0.011, +0.055] | +6.4 % [-3.3, +16.4] | no reliable difference |
| dinov3 | surface: smooth | 323 | 0.605 | 0.099 (-0.506 [-0.528, -0.476]) | 0.098 (-0.507 [-0.521, -0.491]) | -0.001 [-0.020, +0.016] | -0.7 % [-19.5, +16.2] | no reliable difference |
| dinov3 | location: A | 1501 | 0.695 | 0.396 (-0.298 [-0.338, -0.256]) | 0.386 (-0.308 [-0.345, -0.268]) | -0.010 [-0.035, +0.016] | -2.6 % [-9.4, +4.2] | no reliable difference |
| dinov3 | whole | 1501 | 0.695 | 0.396 (-0.298 [-0.338, -0.256]) | 0.386 (-0.308 [-0.345, -0.268]) | -0.010 [-0.035, +0.016] | -2.6 % [-9.4, +4.2] | no reliable difference |

✗ = that view does NOT beat the training-mean constant in that row (CI not below 0).

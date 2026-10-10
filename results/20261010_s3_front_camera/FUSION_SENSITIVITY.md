# Addendum E — drone + front camera together (B) and camera-mount sensitivity (C)

REAL data, 885 paired patches (C: each variant's own paired set), 5 spatial-block folds, ResNet18, 3 seeds averaged. Δ = RMSE(first) − RMSE(second); 95 % paired cluster bootstrap over blocks.

## B — fusion

| target | RMSE drone | RMSE front | RMSE ensemble (B1) | RMSE fused (B2) | RMSE surface oracle | B2 − best single [CI] | B2 − oracle [CI] | B1 − oracle [CI] |
|---|---|---|---|---|---|---|---|---|
| Mz | 0.1700 | 0.1728 | 0.1607 | 0.1575 | 0.1688 | -0.0125 [-0.0291, 0.0003] (drone) | -0.0113 [-0.0268, 0.0010] | -0.0081 [-0.0248, 0.0055] |
| Momega | 0.0308 | 0.0287 | 0.0286 | 0.0296 | 0.0292 | 0.0009 [-0.0014, 0.0035] (front) | 0.0005 [-0.0020, 0.0038] | -0.0006 [-0.0032, 0.0026] |
| E_motor_J | 28.3 | 26.6 | 26.2 | 27.1 | 29.4 | 0.5 [-1.4, 2.0] (front) | -2.3 [-4.5, -0.5] | -3.2 [-5.3, -1.3] |

## C — camera-mount sensitivity (Mz)

| mount (height, tilt up) | n | RMSE drone | RMSE front | front − drone [CI] |
|---|---|---|---|---|
| **0.50 m, 3.5° (main)** | 885 | 0.170 | 0.173 | +0.003 [-0.024, +0.025] |
| 0.45 m, 2.0° | 892 | 0.172 | 0.171 | -0.001 [-0.023, +0.018] |
| 0.45 m, 5.0° | 879 | 0.168 | 0.171 | +0.003 [-0.022, +0.022] |
| 0.55 m, 2.0° | 887 | 0.169 | 0.171 | +0.002 [-0.023, +0.024] |
| 0.55 m, 5.0° | 862 | 0.170 | 0.168 | -0.001 [-0.029, +0.020] |

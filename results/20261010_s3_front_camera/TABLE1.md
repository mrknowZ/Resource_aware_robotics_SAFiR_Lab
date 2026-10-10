# Table I on REAL Jackal data — drone (UAV) vs front camera (UGV), same 885 patches

Out-of-fold RMSE, seeds averaged; 5 spatial-block folds. Δ = RMSE_UGV − RMSE_UAV (> 0: drone better); paper figure = 100·Δ/RMSE_UGV. 95 % paired cluster bootstrap over blocks (5000). Front-camera mount ESTIMATED (0.50 m, 3.5° up), not measured.

## Mz — resnet18

| subset | n | RMSE UAV | RMSE UGV | UGV − UAV [CI] | paper % [CI] | verdict |
|---|---|---|---|---|---|---|
| whole | 885 | 0.170 | 0.173 | 0.003 [-0.024, 0.025] | +1.6 % [-16.2, +13.3] | no reliable difference |
| asphalt | 345 | 0.096 | 0.116 | 0.020 [-0.002, 0.040] | +17.2 % [-1.8, +29.6] | no reliable difference |
| concrete | 63 | 0.109 | 0.130 | 0.020 [-0.003, 0.072] | +15.6 % [-3.3, +33.1] | no reliable difference |
| grass | 250 | 0.199 | 0.165 | -0.034 [-0.081, 0.032] | -20.5 % [-56.5, +16.0] | no reliable difference |
| gravel_packed | 130 | 0.241 | 0.248 | 0.007 [-0.028, 0.038] | +3.0 % [-17.7, +11.0] | no reliable difference |
| gravel_loose | 50 | 0.242 | 0.261 | 0.018 [-0.026, 0.042] | +7.0 % [-13.6, +13.9] | no reliable difference |
| transition | 47 | 0.162 | 0.230 | 0.068 [0.005, 0.123] | +29.6 % [+2.8, +51.2] | drone better |

## Mz — dinov2

| subset | n | RMSE UAV | RMSE UGV | UGV − UAV [CI] | paper % [CI] | verdict |
|---|---|---|---|---|---|---|
| whole | 885 | 0.187 | 0.179 | -0.009 [-0.051, 0.022] | -4.9 % [-32.7, +11.5] | no reliable difference |
| asphalt | 345 | 0.165 | 0.131 | -0.035 [-0.125, 0.051] | -26.8 % [-110.0, +34.0] | no reliable difference |
| concrete | 63 | 0.183 | 0.126 | -0.056 [-0.127, 0.033] | -44.6 % [-111.8, +15.3] | no reliable difference |
| grass | 250 | 0.179 | 0.162 | -0.017 [-0.041, 0.005] | -10.5 % [-25.3, +3.1] | no reliable difference |
| gravel_packed | 130 | 0.233 | 0.255 | 0.022 [0.000, 0.061] | +8.8 % [+0.1, +23.8] | drone better |
| gravel_loose | 50 | 0.235 | 0.268 | 0.033 [0.011, 0.046] | +12.4 % [+4.8, +15.7] | drone better |
| transition | 47 | 0.192 | 0.241 | 0.050 [0.024, 0.077] | +20.7 % [+10.1, +33.2] | drone better |

## Mz — dinov3

| subset | n | RMSE UAV | RMSE UGV | UGV − UAV [CI] | paper % [CI] | verdict |
|---|---|---|---|---|---|---|
| whole | 885 | 0.186 | 0.176 | -0.010 [-0.054, 0.022] | -5.7 % [-36.2, +11.0] | no reliable difference |
| asphalt | 345 | 0.161 | 0.114 | -0.047 [-0.126, 0.034] | -41.2 % [-113.5, +26.2] | no reliable difference |
| concrete | 63 | 0.185 | 0.120 | -0.065 [-0.126, 0.020] | -53.9 % [-111.6, +10.1] | no reliable difference |
| grass | 250 | 0.177 | 0.161 | -0.015 [-0.036, 0.004] | -9.4 % [-22.7, +2.5] | no reliable difference |
| gravel_packed | 130 | 0.240 | 0.260 | 0.020 [-0.011, 0.053] | +7.7 % [-6.4, +17.2] | no reliable difference |
| gravel_loose | 50 | 0.223 | 0.286 | 0.063 [0.033, 0.080] | +21.9 % [+13.7, +25.6] | drone better |
| transition | 47 | 0.194 | 0.238 | 0.044 [0.002, 0.077] | +18.4 % [+1.0, +30.8] | drone better |

## Momega — resnet18

| subset | n | RMSE UAV | RMSE UGV | UGV − UAV [CI] | paper % [CI] | verdict |
|---|---|---|---|---|---|---|
| whole | 885 | 0.0308 | 0.0287 | -0.0021 [-0.0076, 0.0025] | -7.3 % [-29.9, +7.7] | no reliable difference |
| asphalt | 345 | 0.0188 | 0.0170 | -0.0018 [-0.0050, 0.0023] | -10.6 % [-41.0, +12.0] | no reliable difference |
| concrete | 63 | 0.0215 | 0.0298 | 0.0082 [-0.0047, 0.0322] | +27.7 % [-44.6, +53.6] | no reliable difference |
| grass | 250 | 0.0454 | 0.0397 | -0.0057 [-0.0162, 0.0056] | -14.4 % [-50.7, +11.9] | no reliable difference |
| gravel_packed | 130 | 0.0202 | 0.0188 | -0.0014 [-0.0049, 0.0041] | -7.7 % [-28.5, +22.4] | no reliable difference |
| gravel_loose | 50 | 0.0263 | 0.0282 | 0.0019 [-0.0010, 0.0055] | +6.6 % [-3.0, +21.7] | no reliable difference |
| transition | 47 | 0.0426 | 0.0450 | 0.0024 [-0.0055, 0.0079] | +5.3 % [-39.7, +11.3] | no reliable difference |

## E_motor_J — resnet18

| subset | n | RMSE UAV | RMSE UGV | UGV − UAV [CI] | paper % [CI] | verdict |
|---|---|---|---|---|---|---|
| whole | 885 | 28.3 | 26.6 | -1.8 [-3.8, -0.4] | -6.7 % [-18.5, -1.4] | front better |
| asphalt | 345 | 18.5 | 16.2 | -2.3 [-5.1, 0.6] | -14.5 % [-38.9, +3.7] | no reliable difference |
| concrete | 63 | 33.4 | 30.5 | -2.9 [-9.0, 0.2] | -9.4 % [-71.3, +0.8] | no reliable difference |
| grass | 250 | 37.8 | 38.2 | 0.4 [-3.2, 4.1] | +1.1 % [-12.3, +8.8] | no reliable difference |
| gravel_packed | 130 | 24.5 | 16.3 | -8.2 [-21.8, -3.2] | -50.4 % [-105.3, -20.9] | front better |
| gravel_loose | 50 | 18.7 | 20.5 | 1.8 [1.6, 3.6] | +8.9 % [+6.4, +26.6] | drone better |
| transition | 47 | 38.7 | 34.5 | -4.2 [-10.3, 5.4] | -12.3 % [-27.4, +15.1] | no reliable difference |

## Fig. 3 — front camera, Mz, ResNet18 trained on all distances (1 seed): RMSE per camera-distance bin

| distance (m) | n views | RMSE |
|---|---|---|
| 2–3 | 636 | 0.171 |
| 3–4 | 1534 | 0.174 |
| 4–5 | 1664 | 0.179 |
| 5–6 | 1679 | 0.184 |
| 6–7 | 1661 | 0.186 |
| 7–8 | 1638 | 0.185 |
| 8–9 | 83 | 0.222 |
| 9–10 | 34 | 0.289 |

Drone (UAV) RMSE on the same patches, for reference: 0.170.

## Fig. 4 — drone patches blurred to simulate front-camera distance, Mz, ResNet18 (1 seed)

| simulated distance (m) | RMSE |
|---|---|
| 0 | 0.172 |
| 2 | 0.208 |
| 3 | 0.189 |
| 4 | 0.175 |
| 5 | 0.185 |
| 6 | 0.192 |
| 7 | 0.204 |
| 8 | 0.204 |
| 10 | 0.228 |

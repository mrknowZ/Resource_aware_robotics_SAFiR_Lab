# ResNet18 like the paper: drone vs front camera, same 887 spots (REAL Jackal, session 3)

Front patches re-cut with the depth-measured mount (0.452 m, 3.7° up). Paper protocol: fine-tuned ResNet18,
256 px, batch 256, lr 5e-5, 100 epochs, 3 seeds, 5 spatial folds. Δ = RMSE(front) − RMSE(drone): > 0 = drone better.

## vibration Mz (n = 887)

| subset | n | guess | surface type | DRONE | FRONT | front − drone [95 % CI] | paper % [CI] | verdict | old mount: drone / front |
|---|---|---|---|---|---|---|---|---|---|
| whole | 887 | 0.230 | 0.167 | 0.167 | 0.175 | 0.008 [-0.013, 0.025] | +4.3 % [-8.3, +14.3] | no reliable difference | 0.170 / 0.173 |
| asphalt | 345 | 0.181 | 0.107 | 0.102 | 0.128 | 0.026 [-0.009, 0.060] | +20.2 % [-9.0, +38.1] | no reliable difference | 0.096 / 0.116 |
| concrete | 64 | 0.146 | 0.118 | 0.109 | 0.128 | 0.020 [-0.007, 0.069] | +15.4 % [-8.9, +32.5] | no reliable difference | 0.109 / 0.130 |
| grass | 252 | 0.154 | 0.157 | 0.187 | 0.159 | -0.028 [-0.056, 0.006] | -17.6 % [-37.0, +3.5] | no reliable difference | 0.199 / 0.165 |
| gravel_loose | 49 | 0.390 | 0.250 | 0.257 | 0.261 | 0.004 [-0.130, 0.027] | +1.6 % [-411.0, +9.3] | no reliable difference | 0.242 / 0.261 |
| gravel_packed | 130 | 0.362 | 0.234 | 0.234 | 0.248 | 0.013 [-0.002, 0.027] | +5.4 % [-1.2, +8.8] | no reliable difference | 0.241 / 0.248 |
| transition | 47 | 0.280 | 0.280 | 0.169 | 0.243 | 0.075 [0.019, 0.121] | +30.7 % [+8.7, +45.6] | drone better | 0.162 / 0.230 |

## bumpiness Mω (n = 887)

| subset | n | guess | surface type | DRONE | FRONT | front − drone [95 % CI] | paper % [CI] | verdict | old mount: drone / front |
|---|---|---|---|---|---|---|---|---|---|
| whole | 887 | 0.0550 | 0.0290 | 0.0317 | 0.0284 | -0.0033 [-0.0107, 0.0030] | -11.5 % [-42.9, +9.1] | no reliable difference | 0.0308 / 0.0287 |
| asphalt | 345 | 0.0459 | 0.0163 | 0.0182 | 0.0144 | -0.0038 [-0.0091, 0.0021] | -26.3 % [-77.9, +14.3] | no reliable difference | 0.0188 / 0.0170 |
| concrete | 64 | 0.0328 | 0.0130 | 0.0206 | 0.0311 | 0.0105 [-0.0168, 0.0407] | +33.7 % [-139.3, +61.7] | no reliable difference | 0.0215 / 0.0298 |
| grass | 252 | 0.0814 | 0.0414 | 0.0477 | 0.0404 | -0.0073 [-0.0204, 0.0067] | -17.9 % [-59.4, +16.0] | no reliable difference | 0.0454 / 0.0397 |
| gravel_loose | 49 | 0.0248 | 0.0289 | 0.0273 | 0.0277 | 0.0004 [-0.0021, 0.0173] | +1.4 % [-6.0, +50.9] | no reliable difference | 0.0263 / 0.0282 |
| gravel_packed | 130 | 0.0217 | 0.0179 | 0.0199 | 0.0177 | -0.0022 [-0.0064, 0.0016] | -12.5 % [-38.1, +10.1] | no reliable difference | 0.0202 / 0.0188 |
| transition | 47 | 0.0526 | 0.0526 | 0.0430 | 0.0441 | 0.0011 [-0.0059, 0.0055] | +2.5 % [-36.4, +7.8] | no reliable difference | 0.0426 / 0.0450 |

## Mp battery energy (J) (n = 887)

| subset | n | guess | surface type | DRONE | FRONT | front − drone [95 % CI] | paper % [CI] | verdict | old mount: drone / front |
|---|---|---|---|---|---|---|---|---|---|
| whole | 887 | 63.5 | 53.8 | 56.0 | 58.4 | 2.4 [-1.5, 6.3] | +4.2 % [-2.8, +9.9] | no reliable difference | – |
| asphalt | 345 | 45.3 | 40.4 | 48.8 | 46.1 | -2.7 [-5.6, 0.5] | -5.8 % [-12.6, +1.0] | no reliable difference | – |
| concrete | 64 | 76.1 | 90.6 | 78.9 | 82.3 | 3.5 [-4.6, 8.5] | +4.2 % [-8.2, +9.9] | no reliable difference | – |
| grass | 252 | 81.9 | 61.4 | 61.2 | 67.9 | 6.7 [0.5, 12.2] | +9.9 % [+0.8, +14.8] | drone better | – |
| gravel_loose | 49 | 45.5 | 44.1 | 51.1 | 48.9 | -2.2 [-30.2, 0.4] | -4.5 % [-1446.3, +0.9] | no reliable difference | – |
| gravel_packed | 130 | 63.0 | 43.4 | 50.0 | 55.0 | 5.0 [-10.5, 14.3] | +9.1 % [-22.9, +24.5] | no reliable difference | – |
| transition | 47 | 63.7 | 63.7 | 58.8 | 62.7 | 3.9 [-10.1, 12.2] | +6.2 % [-24.1, +17.2] | no reliable difference | – |

## motor energy (J) (n = 887)

| subset | n | guess | surface type | DRONE | FRONT | front − drone [95 % CI] | paper % [CI] | verdict | old mount: drone / front |
|---|---|---|---|---|---|---|---|---|---|
| whole | 887 | 46.8 | 30.3 | 28.8 | 26.4 | -2.4 [-4.7, -0.5] | -8.9 % [-22.9, -2.2] | front better | 28.3 / 26.6 |
| asphalt | 345 | 27.2 | 17.2 | 17.9 | 16.6 | -1.2 [-3.9, 1.7] | -7.5 % [-25.5, +11.0] | no reliable difference | 18.5 / 16.2 |
| concrete | 64 | 41.1 | 50.7 | 37.0 | 27.7 | -9.3 [-22.7, -0.3] | -33.4 % [-43.2, -1.7] | front better | 33.4 / 30.5 |
| grass | 252 | 65.1 | 38.5 | 37.6 | 37.8 | 0.3 [-5.2, 4.8] | +0.7 % [-20.9, +9.1] | no reliable difference | 37.8 / 38.2 |
| gravel_loose | 49 | 16.2 | 14.9 | 20.0 | 17.1 | -2.9 [-4.3, 22.5] | -17.1 % [-22.4, +71.8] | no reliable difference | 18.7 / 20.5 |
| gravel_packed | 130 | 55.7 | 23.5 | 25.0 | 18.8 | -6.2 [-23.3, 1.0] | -33.3 % [-147.7, +5.3] | no reliable difference | 24.5 / 16.3 |
| transition | 47 | 43.9 | 43.9 | 41.3 | 33.8 | -7.5 [-12.6, 2.7] | -22.1 % [-35.7, +9.4] | no reliable difference | 38.7 / 34.5 |


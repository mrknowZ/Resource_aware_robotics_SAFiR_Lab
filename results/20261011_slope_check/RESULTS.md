# Does slope explain "same spot, different vibration"? (REAL)

Sign check: LiDAR slope ahead vs IMU pitch, Spearman -0.62 → uphill = − IMU pitch. Both slope sources agree.

## 1. Same spot, driven up vs down

| recording | pairs (opposite directions) | mean slope of the spot ° | Mz uphill − Mz downhill [95 % CI] | Spearman(ΔMz, Δslope) |
|---|---|---|---|---|
| s1 | 145 | 0.1 | +0.069 [+0.043, +0.095] | 0.02 |
| s2 | 230 | 1.9 | +0.087 [+0.051, +0.123] | -0.13 |
| s3r1 | 72 | 0.5 | -0.059 [-0.115, -0.008] | -0.45 |
| s3r2 | 14 | 2.4 | +0.165 [+0.111, +0.220] | -0.13 |

## 2. Within one surface: does vibration follow the slope?

| recording | surface | n | Spearman(Mz, uphill grade) | Spearman(Mz, steepness) | slope range (p10–p90) ° |
|---|---|---|---|---|---|
| s1 | asphalt | 859 | 0.33 | -0.26 | -1.8 … -0.1 |
| s2 | grass | 670 | -0.10 | -0.22 | -3.3 … 5.8 |
| s3r1 | asphalt | 346 | 0.01 | 0.04 | 0.7 … 1.8 |
| s3r1 | concrete | 74 | -0.11 | 0.11 | -4.2 … 5.9 |
| s3r1 | gravel_loose | 57 | 0.30 | 0.30 | 0.8 … 3.2 |
| s3r1 | gravel_packed | 130 | 0.37 | -0.74 | -2.3 … 1.6 |
| s3r1 | transition | 64 | -0.24 | -0.22 | -1.1 … 3.8 |
| s3r2 | grass | 255 | -0.25 | 0.13 | -2.9 … 5.5 |

## 3. Does slope seen BEFORE driving (LiDAR) improve the prediction?

Ridge on surface type vs surface type + LiDAR slope (+ steepness). Negative = slope helps.

| test | n | RMSE surface only | RMSE surface + slope | difference [95 % CI] | verdict |
|---|---|---|---|---|---|
| within s1 (40 m blocks) | 857 | 0.156 | 0.156 | -0.001 [-0.007, +0.009] | INCONCLUSIVE |
| within s2 (40 m blocks) | 668 | 0.209 | 0.213 | +0.004 [-0.000, +0.009] | INCONCLUSIVE |
| within s3r1 (40 m blocks) | 697 | 0.203 | 0.232 | +0.029 [+0.012, +0.055] | FAIL |
| within s3r2 (40 m blocks) | 255 | 0.164 | 0.181 | +0.017 [+0.009, +0.027] | FAIL |
| cross-day: train s3 → test s1 + s2 | 1525 | 0.197 | 0.209 | +0.012 [+0.007, +0.017] | FAIL |

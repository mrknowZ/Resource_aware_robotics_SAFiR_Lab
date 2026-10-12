# Leak controls for the whole-frame DINOv2 result (post-hoc, paper-protocol head, 3 seeds)

1460 patches with all features. Δ vs B crop and vs A surface; PASS = 95 % CI < 0.

## J1 — Mz — all test patches (n = 570)

| features | RMSE | − B crop [95 % CI] | verdict | − A surface [95 % CI] | verdict |
|---|---|---|---|---|---|
| A surface | 0.199 | -0.007 [-0.043, +0.028] | INCONCLUSIVE | – | – |
| B crop | 0.207 | – | – | +0.007 [-0.028, +0.043] | INCONCLUSIVE |
| C whole | 0.157 | -0.049 [-0.076, -0.020] | PASS | -0.042 [-0.066, -0.016] | PASS |
| C whole, robot masked | 0.165 | -0.042 [-0.068, -0.011] | PASS | -0.034 [-0.064, -0.002] | PASS |
| R surroundings only, robot masked | 0.165 | -0.042 [-0.069, -0.011] | PASS | -0.034 [-0.061, -0.004] | PASS |

## J1 — Mz — block cores (> 10 m from training) (n = 333)

| features | RMSE | − B crop [95 % CI] | verdict | − A surface [95 % CI] | verdict |
|---|---|---|---|---|---|
| A surface | 0.197 | +0.006 [-0.048, +0.057] | INCONCLUSIVE | – | – |
| B crop | 0.191 | – | – | -0.006 [-0.057, +0.048] | INCONCLUSIVE |
| C whole | 0.152 | -0.039 [-0.077, -0.003] | PASS | -0.045 [-0.075, -0.009] | PASS |
| C whole, robot masked | 0.160 | -0.031 [-0.071, +0.011] | INCONCLUSIVE | -0.037 [-0.076, +0.015] | INCONCLUSIVE |
| R surroundings only, robot masked | 0.163 | -0.028 [-0.068, +0.012] | INCONCLUSIVE | -0.034 [-0.067, +0.012] | INCONCLUSIVE |

## J2 — Mz — all test patches (n = 890)

| features | RMSE | − B crop [95 % CI] | verdict | − A surface [95 % CI] | verdict |
|---|---|---|---|---|---|
| A surface | 0.175 | -0.054 [-0.070, -0.039] | PASS | – | – |
| B crop | 0.228 | – | – | +0.054 [+0.039, +0.070] | FAIL |
| C whole | 0.191 | -0.037 [-0.051, -0.025] | PASS | +0.016 [+0.009, +0.025] | FAIL |
| C whole, robot masked | 0.192 | -0.037 [-0.050, -0.024] | PASS | +0.017 [+0.008, +0.026] | FAIL |
| R surroundings only, robot masked | 0.188 | -0.041 [-0.056, -0.026] | PASS | +0.013 [+0.006, +0.021] | FAIL |


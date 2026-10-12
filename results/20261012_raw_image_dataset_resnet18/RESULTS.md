# Addendum M — own dataset from raw drone and front images (REAL Jackal, session 3)

Track points: 2808 (every 0.35 m); steady with a surface: 523. With a drone feature: 519; front NEAR (2–5 m): 517; front FAR (5–10 m): 522.

Paper head (384-256-64-1 sigmoid, 3 seeds). Δ = RMSE(first) − RMSE(second); PASS = 95 % CI < 0.

## J1 — Mz — drone — all (n = 519)

RMSE: constant 0.240, surface 0.187, drone 0.192

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | 0.004 [-0.009, 0.018] | INCONCLUSIVE |
| drone - constant | -0.048 [-0.072, -0.023] | PASS |

## J1 — Mz — drone — > 10 m from training (n = 262)

RMSE: constant 0.196, surface 0.181, drone 0.166

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | -0.015 [-0.031, 0.004] | INCONCLUSIVE |
| drone - constant | -0.029 [-0.061, 0.001] | INCONCLUSIVE |

## J1 — Mz — front NEAR 2–5 m — all (n = 517)

RMSE: constant 0.239, surface 0.187, near 0.182

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| near - surface | -0.005 [-0.031, 0.018] | INCONCLUSIVE |
| near - constant | -0.057 [-0.075, -0.037] | PASS |

## J1 — Mz — front NEAR 2–5 m — > 10 m from training (n = 263)

RMSE: constant 0.194, surface 0.181, near 0.150

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| near - surface | -0.032 [-0.070, 0.013] | INCONCLUSIVE |
| near - constant | -0.045 [-0.069, -0.015] | PASS |

## J1 — Mz — front FAR 5–10 m — all (n = 522)

RMSE: constant 0.239, surface 0.187, far 0.203

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| far - surface | 0.016 [-0.014, 0.046] | INCONCLUSIVE |
| far - constant | -0.036 [-0.056, -0.014] | PASS |

## J1 — Mz — front FAR 5–10 m — > 10 m from training (n = 265)

RMSE: constant 0.194, surface 0.181, far 0.170

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| far - surface | -0.010 [-0.055, 0.041] | INCONCLUSIVE |
| far - constant | -0.024 [-0.060, 0.017] | INCONCLUSIVE |

## J1 — Mz — paired drone vs NEAR — all (n = 513)

RMSE: constant 0.240, surface 0.188, drone 0.194, near 0.183

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | 0.006 [-0.005, 0.018] | INCONCLUSIVE |
| near - surface | -0.005 [-0.031, 0.018] | INCONCLUSIVE |
| drone - constant | -0.046 [-0.072, -0.018] | PASS |
| near - constant | -0.057 [-0.076, -0.037] | PASS |
| drone - near | 0.011 [-0.010, 0.034] | INCONCLUSIVE |

## J1 — Mz — paired drone vs NEAR — > 10 m from training (n = 259)

RMSE: constant 0.195, surface 0.182, drone 0.171, near 0.151

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | -0.011 [-0.026, 0.002] | INCONCLUSIVE |
| near - surface | -0.031 [-0.070, 0.015] | INCONCLUSIVE |
| drone - constant | -0.024 [-0.062, 0.012] | INCONCLUSIVE |
| near - constant | -0.044 [-0.068, -0.013] | PASS |
| drone - near | 0.020 [-0.026, 0.062] | INCONCLUSIVE |

## J1 — Mz — paired drone vs FAR — all (n = 518)

RMSE: constant 0.240, surface 0.187, drone 0.193, far 0.205

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | 0.006 [-0.008, 0.020] | INCONCLUSIVE |
| far - surface | 0.017 [-0.014, 0.048] | INCONCLUSIVE |
| drone - constant | -0.047 [-0.070, -0.022] | PASS |
| far - constant | -0.035 [-0.055, -0.013] | PASS |
| drone - far | -0.011 [-0.038, 0.015] | INCONCLUSIVE |

## J1 — Mz — paired drone vs FAR — > 10 m from training (n = 261)

RMSE: constant 0.195, surface 0.181, drone 0.168, far 0.170

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | -0.013 [-0.029, 0.005] | INCONCLUSIVE |
| far - surface | -0.011 [-0.056, 0.042] | INCONCLUSIVE |
| drone - constant | -0.027 [-0.060, 0.004] | INCONCLUSIVE |
| far - constant | -0.025 [-0.060, 0.017] | INCONCLUSIVE |
| drone - far | -0.003 [-0.054, 0.041] | INCONCLUSIVE |

## J1 — Mz — CONTROL front sky/buildings only (same frames as NEAR) — all (n = 517)

RMSE: constant 0.239, surface 0.187, sky 0.210

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| sky - surface | 0.023 [-0.007, 0.053] | INCONCLUSIVE |
| sky - constant | -0.029 [-0.050, -0.006] | PASS |

## J1 — Mz — CONTROL front sky/buildings only (same frames as NEAR) — > 10 m from training (n = 263)

RMSE: constant 0.194, surface 0.181, sky 0.168

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| sky - surface | -0.014 [-0.052, 0.031] | INCONCLUSIVE |
| sky - constant | -0.027 [-0.050, 0.001] | INCONCLUSIVE |

## J1 — Momega — drone — all (n = 519)

RMSE: constant 0.0577, surface 0.0253, drone 0.0276

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | 0.0022 [0.0000, 0.0043] | FAIL |
| drone - constant | -0.0301 [-0.0366, -0.0234] | PASS |

## J1 — Momega — drone — > 10 m from training (n = 262)

RMSE: constant 0.0476, surface 0.0188, drone 0.0202

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | 0.0014 [-0.0008, 0.0041] | INCONCLUSIVE |
| drone - constant | -0.0274 [-0.0364, -0.0186] | PASS |

## J1 — Momega — front NEAR 2–5 m — all (n = 517)

RMSE: constant 0.0574, surface 0.0254, near 0.0280

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| near - surface | 0.0025 [0.0008, 0.0047] | FAIL |
| near - constant | -0.0295 [-0.0365, -0.0223] | PASS |

## J1 — Momega — front NEAR 2–5 m — > 10 m from training (n = 263)

RMSE: constant 0.0488, surface 0.0195, near 0.0217

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| near - surface | 0.0022 [0.0001, 0.0047] | FAIL |
| near - constant | -0.0271 [-0.0370, -0.0173] | PASS |

## J1 — Momega — front FAR 5–10 m — all (n = 522)

RMSE: constant 0.0580, surface 0.0255, far 0.0306

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| far - surface | 0.0050 [0.0022, 0.0088] | FAIL |
| far - constant | -0.0274 [-0.0338, -0.0206] | PASS |

## J1 — Momega — front FAR 5–10 m — > 10 m from training (n = 265)

RMSE: constant 0.0489, surface 0.0195, far 0.0235

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| far - surface | 0.0041 [0.0012, 0.0079] | FAIL |
| far - constant | -0.0254 [-0.0345, -0.0160] | PASS |

## J1 — Momega — paired drone vs NEAR — all (n = 513)

RMSE: constant 0.0571, surface 0.0253, drone 0.0275, near 0.0279

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | 0.0022 [0.0001, 0.0042] | FAIL |
| near - surface | 0.0027 [0.0008, 0.0049] | FAIL |
| drone - constant | -0.0296 [-0.0364, -0.0230] | PASS |
| near - constant | -0.0292 [-0.0364, -0.0218] | PASS |
| drone - near | -0.0005 [-0.0031, 0.0020] | INCONCLUSIVE |

## J1 — Momega — paired drone vs NEAR — > 10 m from training (n = 259)

RMSE: constant 0.0475, surface 0.0189, drone 0.0200, near 0.0209

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | 0.0011 [-0.0008, 0.0037] | INCONCLUSIVE |
| near - surface | 0.0020 [-0.0000, 0.0045] | INCONCLUSIVE |
| drone - constant | -0.0275 [-0.0367, -0.0185] | PASS |
| near - constant | -0.0266 [-0.0366, -0.0169] | PASS |
| drone - near | -0.0009 [-0.0038, 0.0019] | INCONCLUSIVE |

## J1 — Momega — paired drone vs FAR — all (n = 518)

RMSE: constant 0.0577, surface 0.0253, drone 0.0276, far 0.0304

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | 0.0023 [0.0001, 0.0044] | FAIL |
| far - surface | 0.0050 [0.0024, 0.0085] | FAIL |
| drone - constant | -0.0300 [-0.0366, -0.0233] | PASS |
| far - constant | -0.0273 [-0.0339, -0.0204] | PASS |
| drone - far | -0.0027 [-0.0062, 0.0002] | INCONCLUSIVE |

## J1 — Momega — paired drone vs FAR — > 10 m from training (n = 261)

RMSE: constant 0.0476, surface 0.0188, drone 0.0202, far 0.0231

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | 0.0014 [-0.0007, 0.0041] | INCONCLUSIVE |
| far - surface | 0.0042 [0.0014, 0.0079] | FAIL |
| drone - constant | -0.0274 [-0.0362, -0.0186] | PASS |
| far - constant | -0.0245 [-0.0337, -0.0154] | PASS |
| drone - far | -0.0029 [-0.0063, 0.0002] | INCONCLUSIVE |

## J1 — Momega — CONTROL front sky/buildings only (same frames as NEAR) — all (n = 517)

RMSE: constant 0.0574, surface 0.0254, sky 0.0401

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| sky - surface | 0.0147 [0.0067, 0.0228] | FAIL |
| sky - constant | -0.0173 [-0.0246, -0.0104] | PASS |

## J1 — Momega — CONTROL front sky/buildings only (same frames as NEAR) — > 10 m from training (n = 263)

RMSE: constant 0.0488, surface 0.0195, sky 0.0342

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| sky - surface | 0.0147 [0.0036, 0.0255] | FAIL |
| sky - constant | -0.0146 [-0.0222, -0.0086] | PASS |

## J3 — Mz — drone — all (n = 133)

RMSE: constant 0.179, surface 0.202, drone 0.207

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | 0.005 [-0.018, 0.025] | INCONCLUSIVE |
| drone - constant | 0.029 [-0.015, 0.072] | INCONCLUSIVE |

## J3 — Mz — front NEAR 2–5 m — all (n = 135)

RMSE: constant 0.175, surface 0.201, near 0.221

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| near - surface | 0.020 [0.008, 0.029] | FAIL |
| near - constant | 0.046 [0.001, 0.090] | FAIL |

## J3 — Mz — front FAR 5–10 m — all (n = 137)

RMSE: constant 0.177, surface 0.202, far 0.248

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| far - surface | 0.045 [0.026, 0.065] | FAIL |
| far - constant | 0.071 [0.018, 0.123] | FAIL |

## J3 — Mz — paired drone vs NEAR — all (n = 131)

RMSE: constant 0.176, surface 0.201, drone 0.210, near 0.220

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | 0.009 [-0.015, 0.029] | INCONCLUSIVE |
| near - surface | 0.019 [0.006, 0.029] | FAIL |
| drone - constant | 0.034 [-0.015, 0.079] | INCONCLUSIVE |
| near - constant | 0.044 [-0.005, 0.090] | INCONCLUSIVE |
| drone - near | -0.010 [-0.032, 0.007] | INCONCLUSIVE |

## J3 — Mz — paired drone vs FAR — all (n = 133)

RMSE: constant 0.178, surface 0.202, drone 0.212, far 0.247

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | 0.010 [-0.015, 0.030] | INCONCLUSIVE |
| far - surface | 0.044 [0.024, 0.065] | FAIL |
| drone - constant | 0.034 [-0.014, 0.080] | INCONCLUSIVE |
| far - constant | 0.068 [0.013, 0.123] | FAIL |
| drone - far | -0.034 [-0.061, -0.015] | PASS |

## J3 — Mz — CONTROL front sky/buildings only (same frames as NEAR) — all (n = 135)

RMSE: constant 0.175, surface 0.201, sky 0.221

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| sky - surface | 0.020 [-0.009, 0.048] | INCONCLUSIVE |
| sky - constant | 0.046 [0.015, 0.074] | FAIL |

## J3 — Momega — drone — all (n = 133)

RMSE: constant 0.1105, surface 0.0700, drone 0.0433

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | -0.0267 [-0.0448, -0.0080] | PASS |
| drone - constant | -0.0672 [-0.0777, -0.0555] | PASS |

## J3 — Momega — front NEAR 2–5 m — all (n = 135)

RMSE: constant 0.1106, surface 0.0710, near 0.0435

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| near - surface | -0.0275 [-0.0423, -0.0109] | PASS |
| near - constant | -0.0670 [-0.0809, -0.0522] | PASS |

## J3 — Momega — front FAR 5–10 m — all (n = 137)

RMSE: constant 0.1107, surface 0.0699, far 0.0534

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| far - surface | -0.0165 [-0.0400, 0.0066] | INCONCLUSIVE |
| far - constant | -0.0573 [-0.0701, -0.0447] | PASS |

## J3 — Momega — paired drone vs NEAR — all (n = 131)

RMSE: constant 0.1103, surface 0.0710, drone 0.0430, near 0.0433

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | -0.0280 [-0.0459, -0.0095] | PASS |
| near - surface | -0.0277 [-0.0426, -0.0105] | PASS |
| drone - constant | -0.0673 [-0.0774, -0.0560] | PASS |
| near - constant | -0.0669 [-0.0817, -0.0521] | PASS |
| drone - near | -0.0004 [-0.0097, 0.0097] | INCONCLUSIVE |

## J3 — Momega — paired drone vs FAR — all (n = 133)

RMSE: constant 0.1105, surface 0.0700, drone 0.0425, far 0.0536

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | -0.0274 [-0.0440, -0.0099] | PASS |
| far - surface | -0.0163 [-0.0401, 0.0076] | INCONCLUSIVE |
| drone - constant | -0.0679 [-0.0796, -0.0551] | PASS |
| far - constant | -0.0568 [-0.0699, -0.0445] | PASS |
| drone - far | -0.0111 [-0.0253, 0.0027] | INCONCLUSIVE |

## J3 — Momega — CONTROL front sky/buildings only (same frames as NEAR) — all (n = 135)

RMSE: constant 0.1106, surface 0.0710, sky 0.0980

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| sky - surface | 0.0270 [0.0009, 0.0514] | FAIL |
| sky - constant | -0.0125 [-0.0180, -0.0070] | PASS |


Run time 238 s on NVIDIA RTX PRO 6000 Blackwell Workstation Edition. Note: baselines differ slightly between rows because each row uses the points that have that feature.

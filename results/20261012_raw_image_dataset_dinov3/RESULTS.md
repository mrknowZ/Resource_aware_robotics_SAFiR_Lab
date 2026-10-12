# Addendum M — own dataset from raw drone and front images (REAL Jackal, session 3)

Track points: 2808 (every 0.35 m); steady with a surface: 523. With a drone feature: 519; front NEAR (2–5 m): 517; front FAR (5–10 m): 522.

Paper head (384-256-64-1 sigmoid, 3 seeds). Δ = RMSE(first) − RMSE(second); PASS = 95 % CI < 0.

## J1 — Mz — drone — all (n = 519)

RMSE: constant 0.240, surface 0.187, drone 0.186

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | -0.001 [-0.017, 0.016] | INCONCLUSIVE |
| drone - constant | -0.054 [-0.082, -0.024] | PASS |

## J1 — Mz — drone — > 10 m from training (n = 262)

RMSE: constant 0.196, surface 0.181, drone 0.179

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | -0.001 [-0.031, 0.032] | INCONCLUSIVE |
| drone - constant | -0.016 [-0.052, 0.018] | INCONCLUSIVE |

## J1 — Mz — front NEAR 2–5 m — all (n = 517)

RMSE: constant 0.239, surface 0.187, near 0.172

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| near - surface | -0.015 [-0.034, 0.002] | INCONCLUSIVE |
| near - constant | -0.067 [-0.087, -0.047] | PASS |

## J1 — Mz — front NEAR 2–5 m — > 10 m from training (n = 263)

RMSE: constant 0.194, surface 0.181, near 0.143

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| near - surface | -0.038 [-0.067, -0.003] | PASS |
| near - constant | -0.051 [-0.070, -0.030] | PASS |

## J1 — Mz — front FAR 5–10 m — all (n = 522)

RMSE: constant 0.239, surface 0.187, far 0.176

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| far - surface | -0.011 [-0.031, 0.008] | INCONCLUSIVE |
| far - constant | -0.063 [-0.084, -0.040] | PASS |

## J1 — Mz — front FAR 5–10 m — > 10 m from training (n = 265)

RMSE: constant 0.194, surface 0.181, far 0.155

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| far - surface | -0.026 [-0.058, 0.014] | INCONCLUSIVE |
| far - constant | -0.040 [-0.062, -0.013] | PASS |

## J1 — Mz — paired drone vs NEAR — all (n = 513)

RMSE: constant 0.240, surface 0.188, drone 0.187, near 0.172

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | -0.000 [-0.016, 0.016] | INCONCLUSIVE |
| near - surface | -0.016 [-0.035, 0.002] | INCONCLUSIVE |
| drone - constant | -0.053 [-0.081, -0.023] | PASS |
| near - constant | -0.068 [-0.088, -0.047] | PASS |
| drone - near | 0.015 [0.001, 0.031] | FAIL |

## J1 — Mz — paired drone vs NEAR — > 10 m from training (n = 259)

RMSE: constant 0.195, surface 0.182, drone 0.181, near 0.144

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | -0.001 [-0.030, 0.032] | INCONCLUSIVE |
| near - surface | -0.037 [-0.067, -0.002] | PASS |
| drone - constant | -0.014 [-0.049, 0.019] | INCONCLUSIVE |
| near - constant | -0.051 [-0.070, -0.030] | PASS |
| drone - near | 0.036 [0.014, 0.058] | FAIL |

## J1 — Mz — paired drone vs FAR — all (n = 518)

RMSE: constant 0.240, surface 0.187, drone 0.186, far 0.177

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | -0.001 [-0.017, 0.015] | INCONCLUSIVE |
| far - surface | -0.011 [-0.031, 0.010] | INCONCLUSIVE |
| drone - constant | -0.054 [-0.080, -0.025] | PASS |
| far - constant | -0.063 [-0.084, -0.040] | PASS |
| drone - far | 0.010 [-0.005, 0.024] | INCONCLUSIVE |

## J1 — Mz — paired drone vs FAR — > 10 m from training (n = 261)

RMSE: constant 0.195, surface 0.181, drone 0.177, far 0.154

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | -0.004 [-0.033, 0.031] | INCONCLUSIVE |
| far - surface | -0.027 [-0.061, 0.016] | INCONCLUSIVE |
| drone - constant | -0.018 [-0.053, 0.016] | INCONCLUSIVE |
| far - constant | -0.041 [-0.064, -0.012] | PASS |
| drone - far | 0.023 [-0.005, 0.046] | INCONCLUSIVE |

## J1 — Mz — CONTROL front sky/buildings only (same frames as NEAR) — all (n = 517)

RMSE: constant 0.239, surface 0.187, sky 0.185

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| sky - surface | -0.003 [-0.026, 0.021] | INCONCLUSIVE |
| sky - constant | -0.054 [-0.077, -0.031] | PASS |

## J1 — Mz — CONTROL front sky/buildings only (same frames as NEAR) — > 10 m from training (n = 263)

RMSE: constant 0.194, surface 0.181, sky 0.148

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| sky - surface | -0.033 [-0.064, 0.002] | INCONCLUSIVE |
| sky - constant | -0.046 [-0.068, -0.021] | PASS |

## J1 — Momega — drone — all (n = 519)

RMSE: constant 0.0577, surface 0.0253, drone 0.0287

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | 0.0033 [0.0002, 0.0063] | FAIL |
| drone - constant | -0.0290 [-0.0372, -0.0206] | PASS |

## J1 — Momega — drone — > 10 m from training (n = 262)

RMSE: constant 0.0476, surface 0.0188, drone 0.0252

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | 0.0064 [0.0014, 0.0117] | FAIL |
| drone - constant | -0.0223 [-0.0350, -0.0104] | PASS |

## J1 — Momega — front NEAR 2–5 m — all (n = 517)

RMSE: constant 0.0574, surface 0.0254, near 0.0270

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| near - surface | 0.0015 [-0.0013, 0.0041] | INCONCLUSIVE |
| near - constant | -0.0305 [-0.0369, -0.0244] | PASS |

## J1 — Momega — front NEAR 2–5 m — > 10 m from training (n = 263)

RMSE: constant 0.0488, surface 0.0195, near 0.0198

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| near - surface | 0.0003 [-0.0019, 0.0025] | INCONCLUSIVE |
| near - constant | -0.0290 [-0.0378, -0.0202] | PASS |

## J1 — Momega — front FAR 5–10 m — all (n = 522)

RMSE: constant 0.0580, surface 0.0255, far 0.0273

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| far - surface | 0.0018 [-0.0008, 0.0048] | INCONCLUSIVE |
| far - constant | -0.0307 [-0.0369, -0.0238] | PASS |

## J1 — Momega — front FAR 5–10 m — > 10 m from training (n = 265)

RMSE: constant 0.0489, surface 0.0195, far 0.0224

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| far - surface | 0.0030 [-0.0002, 0.0072] | INCONCLUSIVE |
| far - constant | -0.0264 [-0.0351, -0.0172] | PASS |

## J1 — Momega — paired drone vs NEAR — all (n = 513)

RMSE: constant 0.0571, surface 0.0253, drone 0.0290, near 0.0267

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | 0.0037 [0.0009, 0.0065] | FAIL |
| near - surface | 0.0014 [-0.0012, 0.0038] | INCONCLUSIVE |
| drone - constant | -0.0282 [-0.0365, -0.0198] | PASS |
| near - constant | -0.0304 [-0.0370, -0.0242] | PASS |
| drone - near | 0.0023 [-0.0009, 0.0057] | INCONCLUSIVE |

## J1 — Momega — paired drone vs NEAR — > 10 m from training (n = 259)

RMSE: constant 0.0475, surface 0.0189, drone 0.0251, near 0.0191

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | 0.0062 [0.0012, 0.0114] | FAIL |
| near - surface | 0.0002 [-0.0019, 0.0025] | INCONCLUSIVE |
| drone - constant | -0.0224 [-0.0350, -0.0106] | PASS |
| near - constant | -0.0284 [-0.0374, -0.0197] | PASS |
| drone - near | 0.0060 [0.0008, 0.0112] | FAIL |

## J1 — Momega — paired drone vs FAR — all (n = 518)

RMSE: constant 0.0577, surface 0.0253, drone 0.0286, far 0.0270

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | 0.0033 [0.0002, 0.0061] | FAIL |
| far - surface | 0.0016 [-0.0007, 0.0045] | INCONCLUSIVE |
| drone - constant | -0.0291 [-0.0372, -0.0208] | PASS |
| far - constant | -0.0307 [-0.0372, -0.0236] | PASS |
| drone - far | 0.0016 [-0.0022, 0.0049] | INCONCLUSIVE |

## J1 — Momega — paired drone vs FAR — > 10 m from training (n = 261)

RMSE: constant 0.0476, surface 0.0188, drone 0.0248, far 0.0218

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | 0.0060 [0.0011, 0.0112] | FAIL |
| far - surface | 0.0030 [-0.0003, 0.0073] | INCONCLUSIVE |
| drone - constant | -0.0228 [-0.0352, -0.0110] | PASS |
| far - constant | -0.0258 [-0.0346, -0.0167] | PASS |
| drone - far | 0.0030 [-0.0037, 0.0088] | INCONCLUSIVE |

## J1 — Momega — CONTROL front sky/buildings only (same frames as NEAR) — all (n = 517)

RMSE: constant 0.0574, surface 0.0254, sky 0.0303

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| sky - surface | 0.0048 [0.0011, 0.0086] | FAIL |
| sky - constant | -0.0272 [-0.0331, -0.0214] | PASS |

## J1 — Momega — CONTROL front sky/buildings only (same frames as NEAR) — > 10 m from training (n = 263)

RMSE: constant 0.0488, surface 0.0195, sky 0.0248

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| sky - surface | 0.0053 [0.0004, 0.0104] | FAIL |
| sky - constant | -0.0240 [-0.0315, -0.0164] | PASS |

## J3 — Mz — drone — all (n = 133)

RMSE: constant 0.179, surface 0.202, drone 0.270

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | 0.068 [0.026, 0.103] | FAIL |
| drone - constant | 0.092 [0.030, 0.153] | FAIL |

## J3 — Mz — front NEAR 2–5 m — all (n = 135)

RMSE: constant 0.175, surface 0.201, near 0.244

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| near - surface | 0.043 [0.030, 0.055] | FAIL |
| near - constant | 0.069 [0.020, 0.114] | FAIL |

## J3 — Mz — front FAR 5–10 m — all (n = 137)

RMSE: constant 0.177, surface 0.202, far 0.281

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| far - surface | 0.078 [0.057, 0.096] | FAIL |
| far - constant | 0.104 [0.045, 0.159] | FAIL |

## J3 — Mz — paired drone vs NEAR — all (n = 131)

RMSE: constant 0.176, surface 0.201, drone 0.276, near 0.243

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | 0.076 [0.032, 0.112] | FAIL |
| near - surface | 0.043 [0.028, 0.055] | FAIL |
| drone - constant | 0.100 [0.040, 0.159] | FAIL |
| near - constant | 0.067 [0.015, 0.114] | FAIL |
| drone - near | 0.033 [-0.018, 0.072] | INCONCLUSIVE |

## J3 — Mz — paired drone vs FAR — all (n = 133)

RMSE: constant 0.178, surface 0.202, drone 0.283, far 0.280

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | 0.081 [0.037, 0.117] | FAIL |
| far - surface | 0.078 [0.055, 0.096] | FAIL |
| drone - constant | 0.105 [0.043, 0.166] | FAIL |
| far - constant | 0.102 [0.040, 0.158] | FAIL |
| drone - far | 0.003 [-0.040, 0.040] | INCONCLUSIVE |

## J3 — Mz — CONTROL front sky/buildings only (same frames as NEAR) — all (n = 135)

RMSE: constant 0.175, surface 0.201, sky 0.250

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| sky - surface | 0.049 [0.027, 0.069] | FAIL |
| sky - constant | 0.075 [0.022, 0.121] | FAIL |

## J3 — Momega — drone — all (n = 133)

RMSE: constant 0.1105, surface 0.0700, drone 0.0342

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | -0.0357 [-0.0486, -0.0216] | PASS |
| drone - constant | -0.0763 [-0.0874, -0.0634] | PASS |

## J3 — Momega — front NEAR 2–5 m — all (n = 135)

RMSE: constant 0.1106, surface 0.0710, near 0.0577

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| near - surface | -0.0133 [-0.0169, -0.0097] | PASS |
| near - constant | -0.0529 [-0.0747, -0.0286] | PASS |

## J3 — Momega — front FAR 5–10 m — all (n = 137)

RMSE: constant 0.1107, surface 0.0699, far 0.0499

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| far - surface | -0.0200 [-0.0250, -0.0152] | PASS |
| far - constant | -0.0608 [-0.0808, -0.0368] | PASS |

## J3 — Momega — paired drone vs NEAR — all (n = 131)

RMSE: constant 0.1103, surface 0.0710, drone 0.0345, near 0.0576

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | -0.0365 [-0.0498, -0.0221] | PASS |
| near - surface | -0.0135 [-0.0171, -0.0097] | PASS |
| drone - constant | -0.0758 [-0.0867, -0.0631] | PASS |
| near - constant | -0.0527 [-0.0755, -0.0282] | PASS |
| drone - near | -0.0231 [-0.0362, -0.0094] | PASS |

## J3 — Momega — paired drone vs FAR — all (n = 133)

RMSE: constant 0.1105, surface 0.0700, drone 0.0335, far 0.0499

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | -0.0365 [-0.0478, -0.0237] | PASS |
| far - surface | -0.0201 [-0.0251, -0.0150] | PASS |
| drone - constant | -0.0770 [-0.0894, -0.0625] | PASS |
| far - constant | -0.0606 [-0.0819, -0.0366] | PASS |
| drone - far | -0.0164 [-0.0270, -0.0058] | PASS |

## J3 — Momega — CONTROL front sky/buildings only (same frames as NEAR) — all (n = 135)

RMSE: constant 0.1106, surface 0.0710, sky 0.0478

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| sky - surface | -0.0231 [-0.0440, -0.0026] | PASS |
| sky - constant | -0.0627 [-0.0709, -0.0537] | PASS |


Run time 310 s on NVIDIA RTX PRO 6000 Blackwell Workstation Edition. Note: baselines differ slightly between rows because each row uses the points that have that feature.

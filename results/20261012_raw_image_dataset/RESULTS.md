# Addendum M — own dataset from raw drone and front images (REAL Jackal, session 3)

Track points: 2808 (every 0.35 m); steady with a surface: 523. With a drone feature: 519; front NEAR (2–5 m): 517; front FAR (5–10 m): 522.

Paper head (384-256-64-1 sigmoid, 3 seeds). Δ = RMSE(first) − RMSE(second); PASS = 95 % CI < 0.

## J1 — Mz — drone — all (n = 519)

RMSE: constant 0.240, surface 0.187, drone 0.183

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | -0.004 [-0.025, 0.019] | INCONCLUSIVE |
| drone - constant | -0.057 [-0.083, -0.028] | PASS |

## J1 — Mz — drone — > 10 m from training (n = 262)

RMSE: constant 0.196, surface 0.181, drone 0.171

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | -0.010 [-0.049, 0.039] | INCONCLUSIVE |
| drone - constant | -0.025 [-0.058, 0.011] | INCONCLUSIVE |

## J1 — Mz — front NEAR 2–5 m — all (n = 517)

RMSE: constant 0.239, surface 0.187, near 0.162

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| near - surface | -0.026 [-0.046, -0.006] | PASS |
| near - constant | -0.078 [-0.099, -0.056] | PASS |

## J1 — Mz — front NEAR 2–5 m — > 10 m from training (n = 263)

RMSE: constant 0.194, surface 0.181, near 0.132

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| near - surface | -0.049 [-0.081, -0.012] | PASS |
| near - constant | -0.062 [-0.079, -0.042] | PASS |

## J1 — Mz — front FAR 5–10 m — all (n = 522)

RMSE: constant 0.239, surface 0.187, far 0.167

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| far - surface | -0.020 [-0.040, -0.001] | PASS |
| far - constant | -0.072 [-0.093, -0.050] | PASS |

## J1 — Mz — front FAR 5–10 m — > 10 m from training (n = 265)

RMSE: constant 0.194, surface 0.181, far 0.142

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| far - surface | -0.038 [-0.072, 0.001] | INCONCLUSIVE |
| far - constant | -0.052 [-0.071, -0.030] | PASS |

## J1 — Mz — paired drone vs NEAR — all (n = 513)

RMSE: constant 0.240, surface 0.188, drone 0.184, near 0.162

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | -0.004 [-0.024, 0.019] | INCONCLUSIVE |
| near - surface | -0.026 [-0.047, -0.006] | PASS |
| drone - constant | -0.056 [-0.083, -0.027] | PASS |
| near - constant | -0.078 [-0.100, -0.057] | PASS |
| drone - near | 0.022 [0.008, 0.037] | FAIL |

## J1 — Mz — paired drone vs NEAR — > 10 m from training (n = 259)

RMSE: constant 0.195, surface 0.182, drone 0.171, near 0.132

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | -0.010 [-0.047, 0.038] | INCONCLUSIVE |
| near - surface | -0.050 [-0.082, -0.011] | PASS |
| drone - constant | -0.024 [-0.057, 0.012] | INCONCLUSIVE |
| near - constant | -0.063 [-0.080, -0.043] | PASS |
| drone - near | 0.039 [0.014, 0.065] | FAIL |

## J1 — Mz — paired drone vs FAR — all (n = 518)

RMSE: constant 0.240, surface 0.187, drone 0.185, far 0.168

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | -0.002 [-0.024, 0.020] | INCONCLUSIVE |
| far - surface | -0.019 [-0.040, 0.001] | INCONCLUSIVE |
| drone - constant | -0.055 [-0.079, -0.028] | PASS |
| far - constant | -0.071 [-0.091, -0.050] | PASS |
| drone - far | 0.017 [0.004, 0.030] | FAIL |

## J1 — Mz — paired drone vs FAR — > 10 m from training (n = 261)

RMSE: constant 0.195, surface 0.181, drone 0.170, far 0.142

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | -0.012 [-0.051, 0.038] | INCONCLUSIVE |
| far - surface | -0.039 [-0.074, 0.002] | INCONCLUSIVE |
| drone - constant | -0.026 [-0.059, 0.011] | INCONCLUSIVE |
| far - constant | -0.053 [-0.071, -0.031] | PASS |
| drone - far | 0.028 [0.006, 0.050] | FAIL |

## J1 — Mz — CONTROL front sky/buildings only (same frames as NEAR) — all (n = 517)

RMSE: constant 0.239, surface 0.187, sky 0.205

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| sky - surface | 0.018 [-0.015, 0.053] | INCONCLUSIVE |
| sky - constant | -0.034 [-0.059, -0.004] | PASS |

## J1 — Mz — CONTROL front sky/buildings only (same frames as NEAR) — > 10 m from training (n = 263)

RMSE: constant 0.194, surface 0.181, sky 0.158

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| sky - surface | -0.023 [-0.060, 0.018] | INCONCLUSIVE |
| sky - constant | -0.036 [-0.060, -0.007] | PASS |

## J1 — Momega — drone — all (n = 519)

RMSE: constant 0.0577, surface 0.0253, drone 0.0270

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | 0.0016 [-0.0014, 0.0045] | INCONCLUSIVE |
| drone - constant | -0.0307 [-0.0380, -0.0232] | PASS |

## J1 — Momega — drone — > 10 m from training (n = 262)

RMSE: constant 0.0476, surface 0.0188, drone 0.0226

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | 0.0038 [-0.0004, 0.0085] | INCONCLUSIVE |
| drone - constant | -0.0250 [-0.0364, -0.0147] | PASS |

## J1 — Momega — front NEAR 2–5 m — all (n = 517)

RMSE: constant 0.0574, surface 0.0254, near 0.0259

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| near - surface | 0.0005 [-0.0019, 0.0027] | INCONCLUSIVE |
| near - constant | -0.0315 [-0.0375, -0.0254] | PASS |

## J1 — Momega — front NEAR 2–5 m — > 10 m from training (n = 263)

RMSE: constant 0.0488, surface 0.0195, near 0.0197

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| near - surface | 0.0001 [-0.0022, 0.0026] | INCONCLUSIVE |
| near - constant | -0.0292 [-0.0373, -0.0209] | PASS |

## J1 — Momega — front FAR 5–10 m — all (n = 522)

RMSE: constant 0.0580, surface 0.0255, far 0.0275

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| far - surface | 0.0020 [-0.0005, 0.0051] | INCONCLUSIVE |
| far - constant | -0.0305 [-0.0366, -0.0239] | PASS |

## J1 — Momega — front FAR 5–10 m — > 10 m from training (n = 265)

RMSE: constant 0.0489, surface 0.0195, far 0.0215

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| far - surface | 0.0020 [-0.0006, 0.0051] | INCONCLUSIVE |
| far - constant | -0.0274 [-0.0358, -0.0186] | PASS |

## J1 — Momega — paired drone vs NEAR — all (n = 513)

RMSE: constant 0.0571, surface 0.0253, drone 0.0271, near 0.0259

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | 0.0018 [-0.0009, 0.0047] | INCONCLUSIVE |
| near - surface | 0.0006 [-0.0015, 0.0028] | INCONCLUSIVE |
| drone - constant | -0.0300 [-0.0376, -0.0224] | PASS |
| near - constant | -0.0312 [-0.0374, -0.0249] | PASS |
| drone - near | 0.0012 [-0.0016, 0.0040] | INCONCLUSIVE |

## J1 — Momega — paired drone vs NEAR — > 10 m from training (n = 259)

RMSE: constant 0.0475, surface 0.0189, drone 0.0225, near 0.0189

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | 0.0036 [-0.0007, 0.0084] | INCONCLUSIVE |
| near - surface | 0.0000 [-0.0022, 0.0026] | INCONCLUSIVE |
| drone - constant | -0.0250 [-0.0365, -0.0147] | PASS |
| near - constant | -0.0286 [-0.0369, -0.0204] | PASS |
| drone - near | 0.0036 [-0.0019, 0.0087] | INCONCLUSIVE |

## J1 — Momega — paired drone vs FAR — all (n = 518)

RMSE: constant 0.0577, surface 0.0253, drone 0.0270, far 0.0273

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | 0.0017 [-0.0012, 0.0045] | INCONCLUSIVE |
| far - surface | 0.0019 [-0.0006, 0.0050] | INCONCLUSIVE |
| drone - constant | -0.0307 [-0.0380, -0.0230] | PASS |
| far - constant | -0.0304 [-0.0367, -0.0235] | PASS |
| drone - far | -0.0003 [-0.0037, 0.0028] | INCONCLUSIVE |

## J1 — Momega — paired drone vs FAR — > 10 m from training (n = 261)

RMSE: constant 0.0476, surface 0.0188, drone 0.0224, far 0.0209

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | 0.0036 [-0.0004, 0.0083] | INCONCLUSIVE |
| far - surface | 0.0021 [-0.0007, 0.0055] | INCONCLUSIVE |
| drone - constant | -0.0252 [-0.0366, -0.0150] | PASS |
| far - constant | -0.0267 [-0.0352, -0.0181] | PASS |
| drone - far | 0.0015 [-0.0036, 0.0060] | INCONCLUSIVE |

## J1 — Momega — CONTROL front sky/buildings only (same frames as NEAR) — all (n = 517)

RMSE: constant 0.0574, surface 0.0254, sky 0.0362

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| sky - surface | 0.0108 [0.0045, 0.0170] | FAIL |
| sky - constant | -0.0212 [-0.0283, -0.0143] | PASS |

## J1 — Momega — CONTROL front sky/buildings only (same frames as NEAR) — > 10 m from training (n = 263)

RMSE: constant 0.0488, surface 0.0195, sky 0.0305

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| sky - surface | 0.0110 [0.0033, 0.0192] | FAIL |
| sky - constant | -0.0183 [-0.0260, -0.0102] | PASS |

## J3 — Mz — drone — all (n = 133)

RMSE: constant 0.179, surface 0.202, drone 0.274

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | 0.072 [0.030, 0.108] | FAIL |
| drone - constant | 0.095 [0.030, 0.161] | FAIL |

## J3 — Mz — front NEAR 2–5 m — all (n = 135)

RMSE: constant 0.175, surface 0.201, near 0.211

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| near - surface | 0.010 [0.001, 0.020] | FAIL |
| near - constant | 0.036 [-0.004, 0.078] | INCONCLUSIVE |

## J3 — Mz — front FAR 5–10 m — all (n = 137)

RMSE: constant 0.177, surface 0.202, far 0.234

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| far - surface | 0.032 [0.021, 0.042] | FAIL |
| far - constant | 0.057 [0.011, 0.103] | FAIL |

## J3 — Mz — paired drone vs NEAR — all (n = 131)

RMSE: constant 0.176, surface 0.201, drone 0.289, near 0.211

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | 0.088 [0.043, 0.127] | FAIL |
| near - surface | 0.011 [0.002, 0.021] | FAIL |
| drone - constant | 0.112 [0.048, 0.179] | FAIL |
| near - constant | 0.035 [-0.008, 0.078] | INCONCLUSIVE |
| drone - near | 0.077 [0.040, 0.108] | FAIL |

## J3 — Mz — paired drone vs FAR — all (n = 133)

RMSE: constant 0.178, surface 0.202, drone 0.278, far 0.234

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | 0.076 [0.033, 0.112] | FAIL |
| far - surface | 0.032 [0.020, 0.043] | FAIL |
| drone - constant | 0.099 [0.033, 0.166] | FAIL |
| far - constant | 0.056 [0.006, 0.103] | FAIL |
| drone - far | 0.044 [0.005, 0.074] | FAIL |

## J3 — Mz — CONTROL front sky/buildings only (same frames as NEAR) — all (n = 135)

RMSE: constant 0.175, surface 0.201, sky 0.194

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| sky - surface | -0.007 [-0.023, 0.014] | INCONCLUSIVE |
| sky - constant | 0.019 [-0.009, 0.044] | INCONCLUSIVE |

## J3 — Momega — drone — all (n = 133)

RMSE: constant 0.1105, surface 0.0700, drone 0.0349

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | -0.0351 [-0.0486, -0.0203] | PASS |
| drone - constant | -0.0756 [-0.0854, -0.0636] | PASS |

## J3 — Momega — front NEAR 2–5 m — all (n = 135)

RMSE: constant 0.1106, surface 0.0710, near 0.0611

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| near - surface | -0.0099 [-0.0139, -0.0065] | PASS |
| near - constant | -0.0494 [-0.0728, -0.0233] | PASS |

## J3 — Momega — front FAR 5–10 m — all (n = 137)

RMSE: constant 0.1107, surface 0.0699, far 0.0511

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| far - surface | -0.0188 [-0.0242, -0.0130] | PASS |
| far - constant | -0.0596 [-0.0789, -0.0361] | PASS |

## J3 — Momega — paired drone vs NEAR — all (n = 131)

RMSE: constant 0.1103, surface 0.0710, drone 0.0346, near 0.0612

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | -0.0365 [-0.0498, -0.0219] | PASS |
| near - surface | -0.0098 [-0.0140, -0.0063] | PASS |
| drone - constant | -0.0757 [-0.0855, -0.0637] | PASS |
| near - constant | -0.0491 [-0.0736, -0.0230] | PASS |
| drone - near | -0.0266 [-0.0412, -0.0110] | PASS |

## J3 — Momega — paired drone vs FAR — all (n = 133)

RMSE: constant 0.1105, surface 0.0700, drone 0.0345, far 0.0511

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| drone - surface | -0.0355 [-0.0474, -0.0220] | PASS |
| far - surface | -0.0189 [-0.0244, -0.0129] | PASS |
| drone - constant | -0.0760 [-0.0874, -0.0625] | PASS |
| far - constant | -0.0594 [-0.0798, -0.0357] | PASS |
| drone - far | -0.0166 [-0.0275, -0.0055] | PASS |

## J3 — Momega — CONTROL front sky/buildings only (same frames as NEAR) — all (n = 135)

RMSE: constant 0.1106, surface 0.0710, sky 0.0705

| comparison | Δ [95 % CI] | verdict |
|---|---|---|
| sky - surface | -0.0005 [-0.0257, 0.0228] | INCONCLUSIVE |
| sky - constant | -0.0400 [-0.0487, -0.0318] | PASS |


Run time 43 s on NVIDIA RTX PRO 6000 Blackwell Workstation Edition. Note: baselines differ slightly between rows because each row uses the points that have that feature.

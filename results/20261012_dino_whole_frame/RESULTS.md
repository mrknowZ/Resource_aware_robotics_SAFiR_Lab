# Addendum L — whole-frame DINOv2 features vs 1.5 m crops (REAL Jackal, session-3 drone video)

1460 of 1468 steady patches got a whole-frame feature (median 5 frames each). By recording: {'s1': 576, 's2': 314, 's3r1': 455, 's3r2': 115}.

A = surface type only; B = DINOv2 on the 1.5 m crop (current method); C = DINOv2 on the whole frame (new).
Same ridge for all (alpha by inner CV). Δ < 0 = first is better. PASS = whole 95 % CI < 0.

## J1 — Mz (n = 570)

| comparison | RMSE first | RMSE second | Δ [95 % CI] | verdict |
|---|---|---|---|---|
| C vs B | 0.247 | 0.244 | 0.003 [-0.047, 0.056] | INCONCLUSIVE |
| C vs A | 0.247 | 0.199 | 0.048 [0.004, 0.095] | FAIL |
| B vs A | 0.244 | 0.199 | 0.045 [0.008, 0.086] | FAIL |

Within-surface ranking (Spearman): B: asphalt -0.17, concrete 0.09, grass -0.14, gravel_loose 0.01, gravel_packed -0.34; C: asphalt 0.16, concrete 0.09, grass 0.08, gravel_loose -0.32, gravel_packed 0.01

## J1 — Momega (n = 570)

| comparison | RMSE first | RMSE second | Δ [95 % CI] | verdict |
|---|---|---|---|---|
| C vs B | 0.0323 | 0.0337 | -0.0014 [-0.0064, 0.0040] | INCONCLUSIVE |
| C vs A | 0.0323 | 0.0240 | 0.0083 [0.0051, 0.0123] | FAIL |
| B vs A | 0.0337 | 0.0240 | 0.0097 [0.0049, 0.0143] | FAIL |

Within-surface ranking (Spearman): B: asphalt -0.00, concrete 0.32, grass -0.13, gravel_loose -0.60, gravel_packed -0.17; C: asphalt 0.39, concrete 0.23, grass -0.11, gravel_loose -0.55, gravel_packed -0.21

## J2 — Mz (n = 890)

| comparison | RMSE first | RMSE second | Δ [95 % CI] | verdict |
|---|---|---|---|---|
| C vs B | 0.250 | 0.231 | 0.019 [-0.004, 0.045] | INCONCLUSIVE |
| C vs A | 0.250 | 0.175 | 0.075 [0.052, 0.102] | FAIL |
| B vs A | 0.231 | 0.175 | 0.056 [0.043, 0.068] | FAIL |

Within-surface ranking (Spearman): B: asphalt -0.02, grass -0.12; C: asphalt 0.05, grass 0.01

## J2 — Momega (n = 890)

| comparison | RMSE first | RMSE second | Δ [95 % CI] | verdict |
|---|---|---|---|---|
| C vs B | 0.0305 | 0.0303 | 0.0002 [-0.0039, 0.0044] | INCONCLUSIVE |
| C vs A | 0.0305 | 0.0274 | 0.0031 [-0.0001, 0.0070] | INCONCLUSIVE |
| B vs A | 0.0303 | 0.0274 | 0.0029 [0.0013, 0.0047] | FAIL |

Within-surface ranking (Spearman): B: asphalt 0.28, grass 0.07; C: asphalt 0.15, grass 0.13

## POST-HOC secondary (not preregistered): the paper-protocol neural head instead of ridge

Same samples and folds; B and C features into the 384-256-64-1 sigmoid head, 3 seeds. A stays the surface ridge.

| test | target | RMSE A surface | RMSE B crop + head | RMSE C whole + head | C − B [95 % CI] | verdict | C − A [95 % CI] | verdict |
|---|---|---|---|---|---|---|---|---|
| J1 | Mz | 0.199 | 0.207 | 0.157 | -0.049 [-0.076, -0.020] | PASS | -0.042 [-0.066, -0.016] | PASS |
| J1 | Momega | 0.0240 | 0.0287 | 0.0251 | -0.0036 [-0.0062, -0.0008] | PASS | 0.0011 [-0.0022, 0.0047] | INCONCLUSIVE |
| J2 | Mz | 0.175 | 0.228 | 0.191 | -0.037 [-0.051, -0.025] | PASS | 0.016 [0.009, 0.025] | FAIL |
| J2 | Momega | 0.0274 | 0.0335 | 0.0288 | -0.0047 [-0.0070, -0.0029] | PASS | 0.0014 [-0.0010, 0.0048] | INCONCLUSIVE |

**Preregistered verdict (Mz):** whole frame vs crop: J1 INCONCLUSIVE, J2 INCONCLUSIVE; whole frame vs surface type: J1 FAIL, J2 FAIL.

## Deployment view (held-out block, J1 fold 0; paper-protocol head trained on the other blocks)

Unknown threshold from 24 training-block frames: 26.5.
- `deploy_s3r1_005904.png`: 81% of in-frame squares known.
- `deploy_s3r1_008304.png`: 70% of in-frame squares known.
- `deploy_s3r2_008880.png`: 99% of in-frame squares known.

Run time 32 s on NVIDIA RTX PRO 6000 Blackwell Workstation Edition.

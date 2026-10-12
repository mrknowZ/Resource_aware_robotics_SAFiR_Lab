# Addendum L — whole-frame DINOv2 features vs 1.5 m crops (REAL Jackal, session-3 drone video)

1458 of 1468 steady patches got a whole-frame feature (median 5 frames each). By recording: {'s1': 576, 's2': 313, 's3r1': 455, 's3r2': 114}.

A = surface type only; B = DINOv2 on the 1.5 m crop (current method); C = DINOv2 on the whole frame (new).
Same ridge for all (alpha by inner CV). Δ < 0 = first is better. PASS = whole 95 % CI < 0.

## J1 — Mz (n = 569)

| comparison | RMSE first | RMSE second | Δ [95 % CI] | verdict |
|---|---|---|---|---|
| C vs B | 0.186 | 0.227 | -0.041 [-0.079, -0.010] | PASS |
| C vs A | 0.186 | 0.199 | -0.013 [-0.042, 0.021] | INCONCLUSIVE |
| B vs A | 0.227 | 0.199 | 0.028 [-0.002, 0.060] | INCONCLUSIVE |

Within-surface ranking (Spearman): B: asphalt -0.03, concrete -0.47, grass -0.16, gravel_loose -0.66, gravel_packed 0.13; C: asphalt 0.00, concrete -0.48, grass 0.03, gravel_loose 0.22, gravel_packed 0.30

## J1 — Momega (n = 569)

| comparison | RMSE first | RMSE second | Δ [95 % CI] | verdict |
|---|---|---|---|---|
| C vs B | 0.0270 | 0.0271 | -0.0001 [-0.0049, 0.0046] | INCONCLUSIVE |
| C vs A | 0.0270 | 0.0240 | 0.0030 [-0.0022, 0.0083] | INCONCLUSIVE |
| B vs A | 0.0271 | 0.0240 | 0.0030 [-0.0006, 0.0071] | INCONCLUSIVE |

Within-surface ranking (Spearman): B: asphalt 0.15, concrete -0.31, grass 0.13, gravel_loose 0.12, gravel_packed -0.10; C: asphalt 0.13, concrete -0.41, grass 0.21, gravel_loose 0.48, gravel_packed 0.25

## J2 — Mz (n = 889)

| comparison | RMSE first | RMSE second | Δ [95 % CI] | verdict |
|---|---|---|---|---|
| C vs B | 0.238 | 0.274 | -0.036 [-0.092, 0.016] | INCONCLUSIVE |
| C vs A | 0.238 | 0.174 | 0.064 [0.037, 0.094] | FAIL |
| B vs A | 0.274 | 0.174 | 0.100 [0.054, 0.149] | FAIL |

Within-surface ranking (Spearman): B: asphalt 0.03, grass 0.05; C: asphalt 0.09, grass -0.08

## J2 — Momega (n = 889)

| comparison | RMSE first | RMSE second | Δ [95 % CI] | verdict |
|---|---|---|---|---|
| C vs B | 0.0336 | 0.0366 | -0.0030 [-0.0113, 0.0039] | INCONCLUSIVE |
| C vs A | 0.0336 | 0.0271 | 0.0065 [0.0026, 0.0107] | FAIL |
| B vs A | 0.0366 | 0.0271 | 0.0095 [0.0034, 0.0179] | FAIL |

Within-surface ranking (Spearman): B: asphalt 0.06, grass 0.13; C: asphalt 0.46, grass 0.11

## POST-HOC secondary (not preregistered): the paper-protocol neural head instead of ridge

Same samples and folds; B and C features into the 384-256-64-1 sigmoid head, 3 seeds. A stays the surface ridge.

| test | target | RMSE A surface | RMSE B crop + head | RMSE C whole + head | C − B [95 % CI] | verdict | C − A [95 % CI] | verdict |
|---|---|---|---|---|---|---|---|---|
| J1 | Mz | 0.199 | 0.200 | 0.173 | -0.027 [-0.057, -0.001] | PASS | -0.026 [-0.051, 0.001] | INCONCLUSIVE |
| J1 | Momega | 0.0240 | 0.0303 | 0.0285 | -0.0018 [-0.0065, 0.0028] | INCONCLUSIVE | 0.0044 [-0.0001, 0.0092] | INCONCLUSIVE |
| J2 | Mz | 0.174 | 0.250 | 0.201 | -0.049 [-0.063, -0.035] | PASS | 0.027 [0.016, 0.040] | FAIL |
| J2 | Momega | 0.0271 | 0.0373 | 0.0337 | -0.0035 [-0.0065, -0.0010] | PASS | 0.0067 [0.0043, 0.0101] | FAIL |

**Preregistered verdict (Mz):** whole frame vs crop: J1 PASS, J2 INCONCLUSIVE; whole frame vs surface type: J1 INCONCLUSIVE, J2 FAIL.

## Deployment view (held-out block, J1 fold 0; paper-protocol head trained on the other blocks)

Unknown threshold from 24 training-block frames: 47.7.
- `deploy_s3r1_005904.png`: 98% of in-frame squares known.
- `deploy_s3r1_008304.png`: 99% of in-frame squares known.
- `deploy_s3r2_008880.png`: 98% of in-frame squares known.

Run time 167 s on NVIDIA RTX PRO 6000 Blackwell Workstation Edition.

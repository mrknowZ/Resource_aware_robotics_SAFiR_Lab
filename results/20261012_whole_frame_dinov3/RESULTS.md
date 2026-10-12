# Addendum L — whole-frame DINOv2 features vs 1.5 m crops (REAL Jackal, session-3 drone video)

1458 of 1468 steady patches got a whole-frame feature (median 5 frames each). By recording: {'s1': 576, 's2': 313, 's3r1': 455, 's3r2': 114}.

A = surface type only; B = DINOv2 on the 1.5 m crop (current method); C = DINOv2 on the whole frame (new).
Same ridge for all (alpha by inner CV). Δ < 0 = first is better. PASS = whole 95 % CI < 0.

## J1 — Mz (n = 569)

| comparison | RMSE first | RMSE second | Δ [95 % CI] | verdict |
|---|---|---|---|---|
| C vs B | 0.227 | 0.226 | 0.001 [-0.045, 0.047] | INCONCLUSIVE |
| C vs A | 0.227 | 0.199 | 0.028 [-0.004, 0.065] | INCONCLUSIVE |
| B vs A | 0.226 | 0.199 | 0.027 [-0.012, 0.069] | INCONCLUSIVE |

Within-surface ranking (Spearman): B: asphalt -0.12, concrete 0.23, grass 0.06, gravel_loose 0.00, gravel_packed 0.30; C: asphalt 0.13, concrete -0.15, grass 0.23, gravel_loose 0.14, gravel_packed -0.24

## J1 — Momega (n = 569)

| comparison | RMSE first | RMSE second | Δ [95 % CI] | verdict |
|---|---|---|---|---|
| C vs B | 0.0386 | 0.0279 | 0.0108 [0.0027, 0.0186] | FAIL |
| C vs A | 0.0386 | 0.0240 | 0.0146 [0.0064, 0.0227] | FAIL |
| B vs A | 0.0279 | 0.0240 | 0.0039 [-0.0004, 0.0084] | INCONCLUSIVE |

Within-surface ranking (Spearman): B: asphalt 0.17, concrete -0.07, grass 0.26, gravel_loose -0.32, gravel_packed -0.01; C: asphalt -0.11, concrete 0.19, grass 0.04, gravel_loose 0.77, gravel_packed -0.57

## J2 — Mz (n = 889)

| comparison | RMSE first | RMSE second | Δ [95 % CI] | verdict |
|---|---|---|---|---|
| C vs B | 0.225 | 0.220 | 0.004 [-0.024, 0.032] | INCONCLUSIVE |
| C vs A | 0.225 | 0.174 | 0.051 [0.032, 0.069] | FAIL |
| B vs A | 0.220 | 0.174 | 0.046 [0.029, 0.065] | FAIL |

Within-surface ranking (Spearman): B: asphalt -0.01, grass -0.06; C: asphalt 0.05, grass -0.01

## J2 — Momega (n = 889)

| comparison | RMSE first | RMSE second | Δ [95 % CI] | verdict |
|---|---|---|---|---|
| C vs B | 0.0322 | 0.0305 | 0.0017 [-0.0025, 0.0059] | INCONCLUSIVE |
| C vs A | 0.0322 | 0.0271 | 0.0051 [0.0017, 0.0088] | FAIL |
| B vs A | 0.0305 | 0.0271 | 0.0034 [0.0018, 0.0053] | FAIL |

Within-surface ranking (Spearman): B: asphalt 0.19, grass 0.08; C: asphalt 0.17, grass -0.06

## POST-HOC secondary (not preregistered): the paper-protocol neural head instead of ridge

Same samples and folds; B and C features into the 384-256-64-1 sigmoid head, 3 seeds. A stays the surface ridge.

| test | target | RMSE A surface | RMSE B crop + head | RMSE C whole + head | C − B [95 % CI] | verdict | C − A [95 % CI] | verdict |
|---|---|---|---|---|---|---|---|---|
| J1 | Mz | 0.199 | 0.196 | 0.166 | -0.030 [-0.063, 0.008] | INCONCLUSIVE | -0.033 [-0.065, 0.005] | INCONCLUSIVE |
| J1 | Momega | 0.0240 | 0.0287 | 0.0287 | -0.0000 [-0.0042, 0.0050] | INCONCLUSIVE | 0.0047 [-0.0003, 0.0107] | INCONCLUSIVE |
| J2 | Mz | 0.174 | 0.236 | 0.191 | -0.045 [-0.063, -0.027] | PASS | 0.017 [0.009, 0.025] | FAIL |
| J2 | Momega | 0.0271 | 0.0341 | 0.0297 | -0.0044 [-0.0068, -0.0023] | PASS | 0.0027 [0.0001, 0.0059] | FAIL |

**Preregistered verdict (Mz):** whole frame vs crop: J1 INCONCLUSIVE, J2 INCONCLUSIVE; whole frame vs surface type: J1 INCONCLUSIVE, J2 FAIL.

## Deployment view (held-out block, J1 fold 0; paper-protocol head trained on the other blocks)

Unknown threshold from 24 training-block frames: 22.3.
- `deploy_s3r1_005904.png`: 49% of in-frame squares known.
- `deploy_s3r1_008304.png`: 72% of in-frame squares known.
- `deploy_s3r2_008880.png`: 99% of in-frame squares known.

Run time 206 s on NVIDIA RTX PRO 6000 Blackwell Workstation Edition.

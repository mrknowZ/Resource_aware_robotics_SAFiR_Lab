# Route-level predictions and exploratory drone slope (Addendum F, parts 2–3) — REAL data

## Route chunks of 10 m — n = 14 chunks in 10 blocks (out-of-fold patch predictions)

| output | measured mean | RMSE fused model | RMSE drone model | RMSE surface oracle | RMSE image-free | fused − oracle [CI] |
|---|---|---|---|---|---|---|
| Energy E (J) | 710 | 42 | 61 | 52 | 224 | -11 [-41, +21] |
| Vibration Mz (mean) | 0.484 | 0.064 | – | 0.069 | 0.189 | -0.005 [-0.027, +0.004] |
| Time T (s), length / commanded speed | 18.9 | – | – | – | 1.84 (MAPE 9.7 %) | – |

Energy MAPE: fused 5.5 %, image-free 28.7 %.

## Route chunks of 20 m — n = 4 chunks in 4 blocks (out-of-fold patch predictions)

| output | measured mean | RMSE fused model | RMSE drone model | RMSE surface oracle | RMSE image-free | fused − oracle [CI] |
|---|---|---|---|---|---|---|
| Energy E (J) | 1485 | 78 | 93 | 72 | 510 | +6 [-41, +32] |
| Vibration Mz (mean) | 0.474 | 0.051 | – | 0.059 | 0.166 | -0.008 [-0.037, +0.005] |
| Time T (s), length / commanded speed | 37.3 | – | – | – | 3.69 (MAPE 9.9 %) | – |

Energy MAPE: fused 5.5 %, image-free 35.1 %.

## EXPLORATORY — does the drone slope add information? (ridge stacking, paired folds, 3 m slope features)

| target | base | RMSE base | RMSE base + slope | difference [CI] |
|---|---|---|---|---|
| Mz | surface oracle | 0.1749 | 0.1770 | 0.0021 [-0.0011, 0.0051] |
| Mz | fused model | 0.1642 | 0.1647 | 0.0005 [-0.0005, 0.0015] |
| Momega | surface oracle | 0.0305 | 0.0310 | 0.0006 [0.0000, 0.0010] |
| Momega | fused model | 0.0305 | 0.0315 | 0.0010 [0.0003, 0.0018] |
| E_motor_J | surface oracle | 30.4 | 30.5 | 0.1 [-0.6, 1.1] |
| E_motor_J | fused model | 27.6 | 27.5 | -0.2 [-0.8, 0.8] |

## Fused drone|front model on a NEW field (train R1 → test R2 grass, 230 patches) — Addendum F.1
| Target | Fused RMSE | Constant | Oracle (R1 grass mean) | G1 vs constant | G2 vs oracle | Spearman within R2 |
|---|---|---|---|---|---|---|
| Mz | 0.176 | 0.155 | 0.169 | FAIL +0.020 [−0.024, +0.061] | FAIL | −0.01 |
| Mω | 0.041 | 0.096 | 0.071 | PASS −0.056 [−0.082, −0.033] | PASS −0.030 [−0.036, −0.021] | 0.06 |
| Mp (J) | 60.3 | 68.0 | 71.0 | FAIL −7.7 [−27.0, +13.5] | PASS −10.7 [−19.2, −0.5] | −0.11 |

**The energy gain over surface type seen in the area folds (Addendum E) is not confirmed on a new field.**
- On new grass, no target is ranked within the field (Spearman ≈ 0).
- The Mω and Mp "passes" reflect a better overall level for that field, not patch-level skill.

## Summary
- **Route level (the professor's outputs):**
  - Chunk energy is predicted to ±5.5 % (MAPE) from the drone + front images, against 29–35 % image-free. This
    matches the surface oracle; within-surface skill is not shown.
  - Time from length / commanded speed has a 9.7 % error. It is mostly a constant speed bias (commanded 0.58 vs
    actual 0.53 m/s), which a speed-loss term could remove.
  - Few chunks (14 at 10 m, 4 at 20 m), because excluded patches break continuity.
- **Exploratory drone slope:** adds nothing to any target.
- **Fused model on a new field:** no within-field skill.

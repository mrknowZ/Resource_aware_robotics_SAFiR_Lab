# Independent-site tests from EXISTING data (C1-front, C3) — REAL Jackal, 2026-10-11

> **CORRECTION 2026-10-11 (data audit, `results/20261011_data_audit/AUDIT.md`):** s1 and s2 were driven on the SAME
> ground as the s3 training patches: 99 % / 100 % of test patches are within 10 m (GNSS) of a training patch of the same
> surface, and the front frames show the same landmarks. This is a **different-day, same-site** test, not an
> independent-site test. The numbers below are unchanged. Read every "independent site" / "different sites" as
> "different days, same sites". The only genuine new-site test is drone R1 → R2.


Preregistered in `results/20261008_jackal_s3_drone_patches/PROTOCOL.md`, Addendum H and Amendment H1, before any
s1/s2 evaluation.
- **Train:** session 3 (7 Oct; 885 paired front patches).
- **Test:** s1 = 26 Sep asphalt road (801 patches) and s2 = 4 Oct grass slope (564), i.e. different days and sites.
- **Statistics:** 10 m-stretch cluster bootstrap (5000).
- **Sensor:** front camera (D435 BEV, mounts estimated per session), because drone video exists only for s3.

## C1-front — does front-camera imagery predict robot response on independent sites?
| Target | Model | vs constant (s3 mean) [95 % CI] | Verdict | vs surface oracle |
|---|---|---|---|---|
| Mz | **ResNet18 (primary)** | −0.009 [−0.020, +0.001] | **INCONCLUSIVE** | FAIL (worse) |
| Mz | DINOv2 | −0.021 [−0.028, −0.015] | PASS | FAIL |
| Mz | DINOv3 | −0.027 [−0.032, −0.021] | PASS | FAIL |
| Mω | **ResNet18 (primary)** | −0.030 [−0.039, −0.020] | **PASS** | FAIL |
| Mω | DINOv2 | −0.036 [−0.044, −0.027] | PASS | FAIL |
| Mω | DINOv3 | −0.039 [−0.046, −0.032] | PASS | FAIL |

- **DINO generalizes better than ResNet18** across sites:
  - Mz: DINOv3 − ResNet18 −0.017 [−0.027, −0.008]; DINOv2 −0.012 [−0.022, −0.003].
  - Mω: DINOv3 −0.009 [−0.013, −0.006]; DINOv2 −0.006 [−0.009, −0.004].
  - This is the project's first reliable DINO advantage. It appears only in the cross-site test (within-site it was
    equal).
- **What is learned is surface-level:**
  - The models rank grass above asphalt on unseen ground (pooled Spearman: Mz 0.31 / 0.53 / 0.59; Mω 0.73–0.77).
  - They compress the gap toward the mean.
  - Within-session ranking is ≈ 0 (Mz Spearman −0.02 to 0.10).
  - None beats the s3 surface oracle.
- **Robustness:** with s2's raw (unreliable) mount estimate, the same pattern holds (ResNet18 inconclusive, DINOv2/v3
  PASS, DINOv3 > ResNet18).

## C3 — LiDAR geometry → Mz (no RGB)
Details: `results/20261011_lidar_baseline/RESULTS.md`.
- **Cross-session:** worse than the constant for Mz (FAIL); Mω inconclusive.
- **Within s3:** inconclusive.
- **The surface oracle (s3 surface means) transfers to s1/s2:** Mz −0.051 [−0.069, −0.034], Mω
  −0.041 [−0.045, −0.036]. Surface type is a robust predictor across days and sites; VLP-16 look-ahead geometry is
  not.

## What this means for the project
1. "Terrain type predicts the Jackal's vibration and bumpiness on independent sites" is supported, both through the
   surface means and through camera models (DINO passes for Mz; all models pass for Mω).
2. No learned model goes beyond surface type, and none ranks patches within a surface.
3. Frozen DINO features generalize better than a fine-tuned ResNet18 on this small dataset.

## Limits
- Front camera, not drone: the drone was only flown in s3.
- One test site per surface (s1 asphalt, s2 grass), so the gravel transfer is untested.
- Camera mounts are estimated.
- s1 frames were H.264-re-encoded.
- Labels are the same 50 Hz IMU band for all sessions.

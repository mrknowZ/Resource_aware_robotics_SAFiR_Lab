# Results — first REAL drone-patch training (Jackal session 3, 2026-10-07 recording; trained 2026-10-09)

> **Correction (2026-10-09, Addendum A at the end):** the R1-only claim that ResNet18 beats surface type for Mω did
> not hold up once the second video (R2 grass field) was added. Read Addendum A before quoting anything here.

**Real data.** 768 drone patches, each matched to the Jackal's measured readings on that ground. 29 spatial blocks,
5 block-grouped folds. The protocol and gates were fixed before training in [`PROTOCOL.md`](PROTOCOL.md) (commit
bb9751b). The training protocol is the same as the simulation Table I. Dataset:
`datasets/20261008_jackal_s3_drone/` (see its README).

## Verdict per preregistered gate
| Target | Model | G1 beats constant | G2 beats surface oracle |
|---|---|---|---|
| Mz (vibration) | ResNet18 | **PASS** −0.063 [−0.086, −0.038] | FAIL −0.006 [−0.027, +0.015] |
| Mz | DINOv2 | **PASS** −0.064 [−0.090, −0.035] | FAIL −0.007 [−0.030, +0.016] |
| Mz | DINOv3 | **PASS** −0.059 [−0.084, −0.032] | FAIL −0.003 [−0.024, +0.018] |
| Mω (bumpiness) | ResNet18 | **PASS** −0.020 [−0.030, −0.009] | **PASS** −0.0071 [−0.0112, −0.0026] |
| Mω | DINOv2 | **PASS** −0.015 [−0.025, −0.003] | FAIL −0.002 [−0.007, +0.003] |
| Mω | DINOv3 | **PASS** −0.014 [−0.024, −0.002] | FAIL −0.001 [−0.006, +0.004] |

The values are the RMSE difference, with 95 % cluster-bootstrap intervals over blocks (5000 resamples, paired).

**Pooled RMSE.**
- Mz: constant 0.240, oracle 0.184, ResNet18 0.177, DINOv2 0.176, DINOv3 0.181. Label sd 0.232.
- Mω: constant 0.0436, oracle 0.0310, ResNet18 0.0240, DINOv2 0.0288, DINOv3 0.0300.

**Model comparison.**
- Mz: no difference between the three models. DINOv2 − ResNet18 −0.001 [−0.012, +0.010]; DINOv3 − ResNet18
  +0.004 [−0.011, +0.019].
- Mω: ResNet18 is better than both DINO models. DINOv2 − ResNet18 +0.0048 [+0.0029, +0.0072]; DINOv3 − ResNet18
  +0.0061 [+0.0038, +0.0086].

## What this means
1. **On real data, drone imagery predicts the robot's vibration and bumpiness well above a constant guess**, for all
   three backbones. This is the first real-robot result of the drone-to-terrain step from the paper.
2. **For Mz, the models do about as well as knowing the surface type.** Their gain over the constant equals the
   surface oracle's (−0.056 [−0.079, −0.032]). This is the same finding as in simulation: "recognises the surface,
   nothing finer".
3. **For Mω, ResNet18, fine-tuned end to end, does better than surface type.** The gain is clearest on grass
   (0.071 vs oracle 0.089) and concrete (0.025 vs 0.039). It still holds with the transition patches removed, where the
   oracle has to fall back to the constant: −0.0060 [−0.0101, −0.0012], n = 712. The frozen DINO features do not show
   this.
4. **No DINO advantage on real data.** That matches the simulation, where no model was superior.

## Sanity checks (done before reading the results)
- Label sd > 0: Mz 0.232, Mω 0.042.
- Every one of the 768 patches was predicted exactly once.
- `validate_splits` passed: no block or source frame crosses a split.
- No robot appears in any patch.
- People were screened out: 46 views (`person_screen.json`).
- Patch position check: median 0.094 m, max 0.376 m.
- The training script reported no errors.

## Limits (read before quoting)
- **One day, one area, one speed (≈ 0.53 m/s), one video covering 15 min of driving.** These are spatial holdouts
  within the same session. They are not new sites or new days.
- **The surfaces were eyeballed by Claude**, not confirmed by the operator. The oracle is only as good as that
  annotation.
- The labels use the patch traversal window (≈ 2.8 s), not the simulation's fixed 2 s. The IMU band is 1–20 Hz at 50 Hz.
- Each model was trained with 3 seeds. Seed-averaged predictions are used.

## Files
- Training runs: `train_Mz/`, `train_Momega/`.
- Gate reports: `GATE_REPORT.md` and `gate_report.json` in each run folder.
- Standard bootstrap: `BOOTSTRAP.md` in each run folder.
- Training logs: `train_*.log`.
- Folds: `folds_blocks5.json`. Labels: `labels/`. Surfaces: `surfaces_r1.json`.
- Step log: `experiments/20261007_jackal_outdoor_s3/drone/WORKLOG.md`.

---

# Addendum A — both videos (R1 + R2 grass field), trained 2026-10-09

There are **982 REAL patches in 36 blocks**. The dataset is `datasets/20261009_jackal_s3_drone_r1r2/` and the
protocol is preregistered as Addendum A in `PROTOCOL.md` (commit fc97d37). R1 surfaces are operator-confirmed.

## Primary test (5 block folds) — `r1r2_blocks_{Mz,Momega}/GATE_REPORT.md`
| Target | Model | G1 vs constant | G2 vs surface oracle |
|---|---|---|---|
| Mz | ResNet18 | **PASS** −0.040 [−0.060, −0.020] | FAIL −0.003 [−0.016, +0.012] |
| Mz | DINOv2 | **PASS** −0.035 [−0.056, −0.011] | FAIL +0.003 [−0.011, +0.017] |
| Mz | DINOv3 | **PASS** −0.032 [−0.055, −0.008] | FAIL +0.006 [−0.008, +0.019] |
| Mω | ResNet18 | **PASS** −0.031 [−0.039, −0.021] | FAIL −0.002 [−0.007, +0.003] |
| Mω | DINOv2 | **PASS** −0.029 [−0.038, −0.019] | FAIL −0.000 [−0.003, +0.003] |
| Mω | DINOv3 | **PASS** −0.029 [−0.039, −0.019] | FAIL −0.001 [−0.004, +0.002] |

There is no difference between the backbones. All intervals for DINO − ResNet18 include 0.

**Correction to the R1-only result above.** There, ResNet18 beat the surface oracle for Mω. With 230 more grass
patches from a second field, that advantage disappears: grass RMSE is 0.045 for ResNet18 and 0.045 for the oracle.
It should not be quoted as an established result. The robust finding is that **drone images predict vibration and
bumpiness about as well as knowing the surface type, and no better.**

## Secondary test: a new site (train R1, test the R2 grass field) — `r1_to_r2_{Mz,Momega}/GATE_REPORT.md`
| Target | Model | G1 vs constant | G2 vs oracle (R1 grass mean) | Spearman within R2 |
|---|---|---|---|---|
| Mz | ResNet18 / DINOv2 / DINOv3 | FAIL: +0.017 / +0.015 / +0.020 | FAIL | −0.05 / −0.04 / −0.11 |
| Mω | ResNet18 | PASS −0.068 [−0.081, −0.050] | PASS −0.018 [−0.028, −0.005] | 0.12 |
| Mω | DINOv2 / DINOv3 | PASS | FAIL | 0.07 / 0.11 |

- **Mz:** on an unseen grass field, no model ranks patches (Spearman ≈ 0) or beats a constant guess.
- **Mω:** ResNet18 passes both gates as preregistered. Its Spearman within R2 is only 0.12, so the gain is a
  better-calibrated level for this field's grass, not ranking of individual patches. That is weaker than G2 was meant
  to show, and it rests on 7 blocks.

## Limits
- One day and one speed.
- The R2 grass annotation has not been confirmed by the operator.
- The people screen v2 is conservative and also drops clean views.

---

# Addendum B — VERIFIED v3 dataset (952 patches, 28 blocks of 20 m), trained 2026-10-10

Every frame, reading and patch was verified first: `results/20261009_s3_verification/VERIFICATION.md`. The protocol is
preregistered as Addendum B plus Amendment B1 in `PROTOCOL.md` (commit 0f4b5f7). Reports: `v3_*/GATE_REPORT.md`.

## Primary test (5 block folds)
| Target | Model | G1 vs constant | G2 vs surface oracle |
|---|---|---|---|
| Mz | ResNet18 | **PASS** −0.052 [−0.078, −0.022] | FAIL +0.004 [−0.011, +0.018] |
| Mz | DINOv2 | FAIL −0.040 [−0.074, +0.006] | FAIL |
| Mz | DINOv3 | FAIL −0.041 [−0.076, +0.004] | FAIL |
| Mω | ResNet18 | **PASS** −0.028 [−0.037, −0.019] | FAIL −0.002 [−0.007, +0.003] |
| Mω | DINOv2 / DINOv3 | **PASS** −0.027 | FAIL −0.001 |

## New field (train R1, test R2 grass)
- **Mz:** every model fails.
- **Mω:** DINOv2 and DINOv3 pass both gates (vs oracle −0.018 [−0.028, −0.008]); ResNet18 passes G1 only.
  - The Spearman within R2 is only 0.13 / 0.25, so the gain is mostly level, not ranking.
  - On the unverified data the result was the opposite (ResNet18 passed, DINO failed), so this result is **not
    robust**.

## What verification changed
- The data is cleaner, but the conclusion is the same: **the drone images predict vibration and bumpiness as well as
  knowing the surface type, and no better.**
- The verification itself shows why: within a surface the readings vary (asphalt 0.16–0.61) on patches that look
  identical.

## Deployment model (preregistered rule)
**ResNet18** is the only backbone passing G1 on both targets, and it has the lowest pooled RMSE.
- None passes G2, so its cost map is documented as a **surface-level** map.
- Final models: `models/20261010_s3_v3_final/resnet18_{Mz,Momega}/`.

# Results — first REAL drone-patch training (Jackal session 3, 2026-10-07 recording; trained 2026-10-09)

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

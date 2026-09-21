# 2026-09-21 — Synthesis: why no model predicts terrain roughness here

> **Interpretation correction:** see [current issue resolution](../docs/status/ISSUE_RESOLUTION_20260921.md). Absence of significance is not proof of no skill; adjacent overlapping windows do not establish a repeatability ceiling; nonlinear encoders can create linear separability. Historical numerical outputs below are unchanged. Clock alignment and planar geometry remain additional unresolved validity assumptions.

Read this before trusting any earlier rank-correlation number in `results/`.

## Headline

Two independent negative findings, both solid; and one retraction that
invalidates every model ranking this project has published.

1. **The aerial imagery carries about one bit of terrain class and nothing
   spatial.** A 1x1 average colour predicts Mz as well as a full 64x64 patch.
2. **n = 167 samples over 9 runs cannot support any model comparison.**
   Fold-to-fold noise (sigma ~0.24-0.36) exceeds every effect ever claimed.
3. **RETRACTED:** the colour-ridge result (rho = +0.347, and today's +0.417) was
   a single-split artefact. Under rotation it is +0.012.

## 1. Every model is indistinguishable from no-skill

Leave-one-run-out over all 9 runs, every sample tested exactly once
(`scripts/loro_cv.py`, seeds 0-2, 40 epochs, CUDA):

| model | pooled rho | fold mean | fold std | min | max | 95% CI of fold mean |
|---|---|---|---|---|---|---|
| colour ridge (7 features) | **+0.012** | −0.004 | 0.340 | −0.456 | +0.444 | [−0.226, +0.218] |
| ResNet18 (random init) | −0.054 | +0.008 | 0.359 | −0.555 | +0.667 | [−0.226, +0.243] |
| DINOv2 | −0.085 | +0.074 | 0.267 | −0.372 | +0.408 | [−0.100, +0.249] |
| DINOv3 | −0.140 | +0.046 | 0.241 | −0.228 | +0.495 | [−0.112, +0.203] |

Every interval spans zero. No model differs from no-skill or from any other.

The effects previously claimed, for scale: published colour ridge **+0.347**,
this session's context-window figure **+0.417**, DINOv2's context gain
**+0.174**. All are smaller than the fold-to-fold standard deviation.

**The published +0.347 is reproducible as fold 2 alone** (test run
`20260920_202904`). It was one held-out run, not a property of the method.

Three independent implementations agree on the pooled colour-ridge value:
+0.012 (this run), +0.012 (`results/20260921_imagery_ceiling`), +0.015
(`results/20260921_feature_probe`).

The same trap caught a second feature set: LBP texture scores **+0.515** on the
fixed split and **+0.043** under rotation.

## 2. The imagery contains no spatial information

Resolution ablation, identical LORO protocol, box-filter downsampling
(`results/20260921_imagery_ceiling`):

| input | pooled rho |
|---|---|
| 64x64 | +0.012 |
| 16x16 | +0.015 |
| 8x8 | +0.009 |
| **1x1 (mean colour only)** | **+0.033** |

A single average colour matches the full patch. No colour space (HSV, Lab) and
no texture family (gradient magnitude, LBP, FFT band energies) beats the 7
colour features by more than noise; the best of anything tried is +0.119, inside
its own fold spread.

This is the ML-side confirmation of `results/20260921_aerial_imagery_has_no_signal`:
the Cesium tiles are blurred to a median Laplacian variance of 1.9e-05 against
1e-3..1e-2 for natural texture, with 90% of image power above 1.15 m wavelength.
**No vision architecture can fix an input that has nothing in it.**

Corollary: frozen DINO features are *worse than raw 8x8 pixels* at separating
vegetation from pavement — AUC 0.644 vs 0.872 on the identical protocol
(`results/20260921_feature_probe`). That is the firmest single result in this
set, because the raw-pixel control is strong in every fold rather than being
swamped by run-to-run noise. A fixed encoder can only discard, not create,
linear separability of a target simpler than its input.

## 3. The labels are not the problem

`results/20260921_label_analysis`:

- **Not a per-run offset.** ICC(1) = 0.087; 88% of Mz variance is within-run.
  Site-holdout evaluation is not being asked to guess an unlearnable constant.
- **Not confounded with dynamics.** Spearman(Mz, speed) ~ 0.01 pooled and
  within-run. A pooled correlation with yaw rate (0.175) collapses to 0.033
  within-run — a Simpson's-paradox artefact.
- **Reproducible.** Consecutive samples 1 m apart differ by a median of 0.0029
  in Mz, about 2% of the label standard deviation. Implied ceiling rho >= 0.96
  (a loose bound: 51 pairs, sensitive to 2 outliers).
- **Weakly spatial.** k-NN on (x, y) alone reaches rho = 0.258 under the same
  holdout — real, but below what the imagery achieves, and its RMSE is worse
  than a train-mean baseline.

So the gap between what is achievable (>= 0.96) and what is achieved (~0) is an
information gap in the imagery, not label noise, not split design, not a
dynamics confound.

## 4. What still stands from earlier today

The geometric work is independent of the statistics and is verified against the
running simulator:

- **Per-vehicle frame bug**, fixed in five places. `simGetVehiclePose` is
  per-vehicle-origin, so with Drone1 spawned at (X=3, Z=-1.0) every patch in the
  2026-09-20 dataset was sampled 3 m from the ground its label was measured on —
  zero overlap in 167 of 167 samples — and the homography's drone height was
  1.0 m short (11% footprint scale error). Verified with the Husky as a fiducial:
  the old convention misses by 3.197 +/- 0.189 m over five geometries, the
  corrected one lands on the vehicle. See
  `results/20260921_homography_alignment_check`.
- **Aerial view selection.** The pipeline paired each label with the frame
  *nearest in time*, which is the instant the robot is parked on the patch:
  once registration was fixed, the robot appeared in 15 of 15 patches. Selection
  now requires the frame to precede the label with the robot clear of the patch.
- **Dataset rebuilt** from the same 9 captures with correct geometry:
  `results/20260921_dataset_rebuild_corrected`, 167 samples, 0 containing the
  robot.

## 5. What to do next

**More runs, not more samples per run.** The variance is between runs, so
denser sampling within a run adds correlated samples and no statistical power.
An effect of the size previously claimed (~0.3) against sigma ~0.3 per fold needs
on the order of 30-50 runs across genuinely varied terrain to detect.

**Or change environment.** In this map the imagery is one bit of colour class.
A site with real texture at 2 m scale — or a sensor that resolves it — is the
only way the vision half of this method can be tested at all.

**Pre-register the comparison.** Fix the protocol (LORO, pooled out-of-fold,
seeds, metric) and the bar before collecting, so the next positive result cannot
be a fold.

## 6. Reproduce

```
python3 scripts/loro_cv.py results/20260921_dataset_rebuild_corrected/dataset/dataset.json \
    <workdir> --metric Mz --epochs 40 --seeds 0 1 2 --device cuda --ridge
python3 scripts/colour_ridge_baseline.py <dataset.json> ridge.json --metric Mz
```

Note `scripts/loro_cv.py` copies the patch directory per fold: the trainers
deliberately refuse patches resolving outside the dataset directory.

# WORKLOG — blur investigation (Blur-investigator agent), 2026-10-03

Question: why does vertical Gaussian blur of the drone patches LOWER the ResNet18 Mz RMSE (≈ −0.03 at d = 3–8 m,
sigma_y 0.8–5 px) in `results/20261002_paper_completion/e3_blur/regionA_p15[_tiltreg]`, while the paper (Fig. 4) finds blur hurts?
Simulation only (HERCULES / Cosys-AirSim, RuralAustralia_Example_01, Region A test track). No commits, no simulator,
no edits to shared code. GPU only via paper_protocol_cv.py's guard and only when GPU_HOLD is absent.

## Step 0 — facts read from code (before any analysis)
- Blur: `paper_protocol_cv.py::blur_vertical` — rows only (sigma_x = 0), reflect pad, radius ceil(4 sigma), applied to
  the STORED 64 px patch (23.4 mm/px) for every image (train views, val, test), then antialiased bilinear resize to
  256 px, ImageNet norm. d=1 (sigma 0.12) gives a kernel of weights [~0,1,~0] → identical to d=0 (confirmed: the
  report rows are identical, which also shows training is deterministic given the inputs).
- Patches: `ml/aerial_features/pipeline.py::aligned_patch` — point-sampled bilinear lookup, no anti-aliasing.
- Folds: 5-fold grouped by patch_id (NOT by run or position); patches every 0.3 m, 1.5 m wide → a test patch's
  along-track neighbours (80 % ground overlap) are mostly in the training split. Multi-view training (random view per
  step), canonical view at val/test. Best-val-RMSE checkpoint over 100 epochs; per-epoch train MSE / val RMSE logged
  in each `metrics.json` history.
- Dataset: 1437 samples (909 seed0 track + 528 permuted held-out track), 22 runs, labels Mz (log1p band power).

## Hypotheses and predictions (written BEFORE running anything)
H1 Aliasing / resampling noise. The 64 px patch is point-sampled from ~18.8 mm/px drone images (1.25x downsample, no
   anti-aliasing) and each view is resampled at a different sub-pixel phase and tilt. High spatial frequencies are then
   view-dependent noise. Predictions: (a) between-view differences of the same patch carry a much larger share of their
   energy at high frequency than the between-surface (signal) differences — per-band "signal-to-view-noise" ratio
   falls toward ~0 at the top bands; (b) the gain should already be present at sigma ≈ 0.4–0.8 px (anti-aliasing scale)
   — observed table: −0.010 at 0.39, −0.032 at 0.81, so consistent; (c) a CPU model on blurred vs raw patches should
   show the same sign if the mechanism is in the input (not in ResNet training dynamics).
H2 Label is a low-frequency (along-track-smoothed) quantity: the label window ≥ 2 s ≈ 1.8 m along track plus Gaussian
   smoothing, longer than the 1.5 m patch, so detail finer than ~decimetres cannot relate to the label. Prediction:
   label-correlated image variance sits in low spatial frequencies (colour, coarse texture); band-power features
   at the highest bands add nothing to a ridge model beyond the low bands.
H3 Regularisation / overfitting: blur reduces memorisable detail with ~1300 training samples. Predictions: with blur
   the final train MSE is HIGHER and the train–val gap smaller than at d=0, while val is better. If train MSE is
   equal or lower with blur, H3 is not the mechanism.
H4 (own) Optimisation speed / under-training: d=0 fold k0 seed 0 picked epoch 92/100. If d=0 models are still
   improving at epoch 100 and blurred ones converge sooner, the "gain" is a fixed-budget artefact. Predictions:
   d=0 best epochs cluster near 100 and its val curve still slopes down at the end; blurred best epochs earlier /
   val curve flat. A longer d=0 run (e.g. 200 epochs) would then close the gap (GPU test, only if needed and allowed).
H5 (own) Spatial-neighbour leakage amplification: with patch_id folds, test patches have overlapping training
   neighbours; blur may make 0.3 m-shifted neighbours look more alike (smoother → more shift-tolerant), helping
   interpolation from neighbours rather than generalisation. Predictions: the blur gain is larger for test patches
   whose nearest along-track neighbours (same run, ≤ 0.35 m) are in training than for those whose neighbours are
   also test; and in a split with no shared position (train seed0 track → test permuted held-out track), the gain
   shrinks or vanishes (GPU test).
H6 (own) Training randomness: any change of input reshuffles the outcome like a new seed. Prediction if H6 true:
   seed-to-seed RMSE spread at fixed d is comparable to 0.03 and the d-curve is noisy rather than smooth. The
   smooth, monotone-then-recovering curve repeated on two datasets argues against it; check per-seed numbers.
H7 (own) Which samples gain: if blur helps by suppressing texture that is misread as roughness (e.g. fine gravel /
   rock-like high-frequency texture on smooth ground), the gain concentrates on specific surfaces and on
   over-predictions. Check per-surface ΔRMSE and the sign of the error change.

Order: CPU first (H6, H3/H4 from histories, H7 & H5 from per-sample predictions, H1/H2 spectra + ridge),
GPU only if a decisive test remains and GPU_HOLD is absent.

## Step 1 — per-seed spread and training histories (H6, H3, H4) — CPU, existing runs
Script `scripts/a1_seeds_histories.py` → `a1_seeds_histories.json`. 15 trainings (5 folds x 3 seeds) per d.
- H6 (training randomness) RULED OUT: per-seed pooled RMSE, uncorrected d0 = 0.393 / 0.366 / 0.374 vs d5 = 0.342 /
  0.346 / 0.350; tilt-corrected d0 = 0.330 / 0.322 / 0.326 vs d5 = 0.304 / 0.293 / 0.296 and d4..d8 all 0.293–0.306.
  Every d3..d6 seed is below every d0 seed on both datasets; seed sd 0.004–0.014 < effect 0.03.
- H4 (under-training at 100 epochs) RULED OUT: mean best epoch d0 = 69 (uncorr.) / 71 (tilt), only 4/15 and 1/15
  trainings pick epoch >= 90; val slope over the last 20 epochs ~0 (-0.0018 and +0.0001 per 10 epochs). Blurred runs
  pick the same or later epochs (75–86).
- H3 (regularisation): train MSE (normalised) at the end RISES monotonically with sigma (uncorr. 0.0021 → 0.0027 at
  d5 → 0.0035 at d10; tilt 0.00046 → 0.00054 → 0.00066) — blur does make the training set harder to fit, as H3
  predicts. But the network interpolates the training set in every case (train MSE 0.0005–0.003 vs val MSE ~0.010–0.013),
  and val MSE − train MSE at the best epoch is unchanged (0.0083 → 0.0084 uncorr; 0.0089 → 0.0076 tilt). So blur does
  not act by reducing memorisation; it changes which function generalises. H3 "classic overfitting" not supported;
  "inductive bias towards low-frequency features" remains possible.

## Step 2 — per-sample breakdown (H7, H5) — CPU, existing predictions
Script `scripts/a2_per_sample.py OUT d` (seed-ensemble predictions as bootstrap_eval.collect; cluster bootstrap by run,
5000; ΔRMSE = blur − d0). NOTE: an average of d3..d8 predictions is an 18-model ensemble vs 3 for d0 and inflates the
gain (−0.041 vs −0.033 at d5), so only single-d comparisons are used below. Outputs `a2_per_sample_d{3,5,7}.json`.
- d5, uncorrected: smooth −0.035 [−0.049, −0.022]; fine gravel −0.022 [−0.041, −0.002]; coarse rock −0.057
  [−0.089, −0.025]; boundary −0.030 [−0.051, −0.009]; seed0 track −0.037; permuted held-out track −0.025.
- d5, tilt-corrected: smooth −0.021 [−0.044, −0.003]; fine −0.036; rock −0.040; boundary −0.025; seed0 −0.026; heldout −0.034.
- H7: gain is on EVERY surface and both error directions (over/under-prediction); no single surface explains it.
  On smooth ground blur mostly removes spread of the error (sd(err) 0.073 → 0.042 uncorr., 0.050 → 0.028 tilt) =
  fewer false "rough" predictions on texture; on rock it reduces the under-prediction spread. → no surface-specific
  mechanism; something general about the input.
- H5 (neighbour leakage): gain is NOT larger for test patches nearer to a training patch (≤ median 0.21 m: −0.034 vs
  > median: −0.032 uncorr.; −0.027 vs −0.030 tilt). Same-run neighbours all in train vs some in test: uncorr. −0.030 vs
  −0.040 (opposite of H5), tilt −0.036 vs −0.019 (H5 direction; same at d3: −0.019 vs −0.007 and d7: −0.037 vs −0.015).
  Mixed; the cross-track test (Step 4, GPU) is the decisive one.

## Step 3 — spatial-frequency analysis of the patches (H1, H2) — CPU
Script `scripts/a3_spectra.py` → `a3_spectra.json`. Luma spectra per stored 64 px patch, vertical (= blurred, along-track)
and horizontal axis, 7 bands k = cycles per 1.5 m patch. (Power transfer of the E3 blur: d3 keeps 76 % at k5-8,
26 % at k13-16, ~0 above k24; d5 keeps 59 % at k3-4, 16 % at k5-8, ~0 above k12; d8 keeps only k <= 2.)
- No aliasing signature: the mean spectrum falls BELOW the k4-16 power law near Nyquist (excess −0.34 log at k17-24,
  −0.64 at k25-32, same in both axes and both datasets). The renderer + bilinear sampling already low-pass the patches;
  there is no excess high-frequency (folded) energy for an anti-alias filter to remove.
- View consistency (ICC of log band power across the ~6 views of a patch) is flat over frequency: vertical 0.60–0.70,
  horizontal 0.66–0.75 (uncorr.); 0.63–0.74 / 0.71–0.81 (tilt). High bands are NOT more view-noisy than low ones.
- Label information: pooled Spearman(log band power, Mz) is 0.41–0.65 at every band (peak k3-12), i.e. texture power
  tells surfaces apart (eta² by surface 0.42–0.76); WITHIN a surface it is ~0 (0.01–0.10) at every band.
- → H1 (aliasing / high-frequency view noise) NOT supported. H2 in its spectral form (high bands irrelevant) NOT
  supported either: high bands carry as much surface information as low ones, in both axes. Since d8 removes all
  vertical structure finer than ~0.75 m and still beats d0, the vertical detail is redundant with the horizontal one
  for surface identity; this does not explain a GAIN.

## Step 4 — where the gain is: between-surface vs within-surface (CPU)
Script `scripts/a4_decompose.py` → `a4_decompose.json`. Surface-type oracle (training-fold mean of the test sample's
strip label incl. "boundary"), same folds. Label variance within surface type = 46 % (uncorr.) / 44 % (tilt) of total.
- Oracle RMSE 0.460 [0.424, 0.495]; ResNet d0 0.359 → beats the oracle by −0.101 [−0.138, −0.063] (tilt: −0.148
  [−0.176, −0.121]) → the ResNet predicts a lot of WITHIN-surface variation.
- Replacing every prediction by its surface mean gives the same RMSE for d0 and all blurred d (0.463 / 0.461 / 0.461) →
  the between-surface (surface-identity) part is NOT changed by blur.
- Within-surface Spearman d0 → d5: fine gravel 0.45 → 0.55, rock 0.49 → 0.62, boundary 0.66 → 0.67, smooth 0.10 → 0.15
  (uncorr.); tilt: fine 0.49 → 0.65, rock 0.68 → 0.75, boundary 0.75 → 0.76, smooth 0.11 → 0.18.
- → The entire blur gain is in within-surface ranking. But Step 3 found no texture statistic that tracks within-surface Mz.

## Step 5 — is within-surface Mz a property of the place? Position baseline (CPU)
Script `scripts/a5_position.py` → `a5_position.json`. NOTE: the seed0 and permuted held-out tracks occupy the SAME xy
area (min distance 0.01 m); the first version mixed them — rerun restricted to same-track training samples.
- Cross-run repeatability (Mz here vs Mz of ANOTHER run of the same track within 0.3 m, within surface): boundary 0.81,
  smooth 0.45, fine gravel 0.21, coarse rock −0.37 (uncorr.; tilt similar). The rock/gravel within-surface label is
  mostly NOT repeatable across runs: it is run-specific (which rocks the wheels hit, smoothing over a ≥ 2 s window).
- No-image position baseline (mean Mz of the fold's training samples of the same track within R m):
  R = 0.5 m: RMSE 0.313 — BETTER than ResNet d0 (0.359; d0 − pos +0.046 [+0.012, +0.081]) and on par with d5 (+0.013).
  Tilt: 0.307 (d0 − pos +0.007 [−0.014, +0.029]; d5 − pos −0.022). Within-surface ρ of this baseline: smooth 0.73,
  fine 0.64, rock 0.51, boundary 0.91. R ≤ 0.3 m falls back to the constant for most samples (lanes/spacing), so it
  is the 0.3 m along-track neighbours of the SAME RUN that carry the label (the label windows overlap, ≥ 2 s ≈ 1.8 m).

## New hypothesis H8 (written before testing it)
H8 Leakage through near-duplicate neighbours, made easier by VERTICAL blur. Folds are by patch_id; the same-run
   neighbours 0.3 m ahead/behind are in the training split 80 % of the time, share ~80 % of the ground, come from the
   same drone frames, and have nearly the same label (overlapping IMU windows). Relative to the test patch they are
   shifted by 12.8 stored px VERTICALLY (along track). A network that memorises training patches can predict the test
   label by matching it to these neighbours; a vertical blur makes images more invariant to vertical shifts and so
   improves that matching. This explains why the gain is purely within-surface and why it lasts to sigma ~5 px.
   Predictions:
   (a) within surface, the d5 − d0 change in prediction moves TOWARDS the same-run training-neighbour label (slope
       of prediction on the leak signal rises with blur); the cross-run place signal does not explain the gain.
   (b) test samples with NO same-run training neighbour within 0.35 m (both neighbours in the test fold) show little
       or no blur gain (small n, ~4 % → expect wide CI).
   (c) image check: a vertical blur raises the correlation between a patch and its 12.8 px-shifted neighbour much
       more than a horizontal blur of the same sigma; and vs other patches of the same surface (non-neighbours) the
       similarity gain is smaller (discrimination of the neighbour improves).
   (d) DECISIVE (GPU): with folds grouped by run (no same-run neighbour in training), the blur gain shrinks to ~0 or
       reverses; or train on the seed0 track and test on the permuted held-out track.

## Step 6 — H8 (a), (b) on existing predictions (CPU)
Script `scripts/a6_leak.py` → `a6_leak.json`. First run used a 0.35 m neighbour radius, but the along-track sample
spacing is 0.33–0.49 m (median 0.35; checked from xy within runs), so it missed half the neighbours → LEAK_R = 0.5 m.
leak = mean Mz of the fold's TRAINING samples of the same run within 0.5 m; place = same for OTHER runs of the same
track within 0.5 m. The target itself = 0.98·leak + 0.05·place (surface fixed effects): the label of a sample is
almost exactly its same-run neighbours' label (overlapping ≥ 2 s IMU windows), NOT the label of the same spot in other runs.
- (a) SUPPORTED. Prediction ~ surface FE + b·leak + c·place: b rises with blur, uncorr. 0.39 → 0.47–0.49 (d3–d8);
  tilt 0.49 → 0.52 / 0.56 / 0.58 (d3 / d5 / d8). Blur shift Δ = p_d − p_0 regressed on (leak − p0) and (place − p0):
  towards leak +0.18 [+0.15, +0.23] (d3), +0.16 [+0.12, +0.22] (d5), +0.21 [+0.17, +0.28] (d8) uncorr.;
  +0.10 [+0.07, +0.14], +0.19 [+0.15, +0.24], +0.22 [+0.15, +0.29] tilt; towards place −0.03…+0.04, CIs around 0.
- (b) Consistent, weak: test samples with NO same-run training neighbour within 0.5 m (n = 159 uncorr., 132 tilt):
  Δ d5 = −0.016 [−0.049, +0.014] and −0.016 [−0.048, +0.018] (d3: +0.002, −0.002; d8: −0.019, −0.003), all CIs
  include 0. Samples with 2 neighbours: −0.034 [−0.052, −0.017] and −0.041 [−0.052, −0.031]. Caveat: the 0-neighbour
  group is small and partly run ends / gaps (different d0 RMSE: 0.39–0.40 vs 0.28–0.33), so it is not a clean control.

## Step 7 — H8 (c) frozen-feature probe (CPU, 2 min 20 s, 32 threads)
Script `scripts/a7_frozen_knn.py` → `a7_frozen_knn.json`. Frozen ImageNet ResNet18 (the E3 initial weights), same
preprocessing, canonical patches, conditions: none / vertical / horizontal at the d3, d5, d8 sigmas / isotropic d5.
- Retrieval: without blur the same-run adjacent patch is already the top-1 cosine neighbour of 56 % (uncorr.) / 53 %
  (tilt) of samples and beaten by < 1 % of all samples. Vertical blur does NOT improve it (d3 60 / 57 %, d5 53 / 51 %,
  d8 35 / 33 %); horizontal is the same (58 / 55 / 42 %). → (c) NOT supported: blur does not make near-duplicates easier
  to find in frozen ImageNet feature space, and there is no vertical-specific effect there.
- kNN (k = 5) regression, E3 training folds: none 0.399 / 0.386; blur changes −0.017…+0.022, no consistent sign, no
  vertical specificity. The leak itself is large: excluding same-run candidates raises kNN RMSE to 0.477 / 0.486.
- So a frozen feature + kNN does not reproduce the E3 blur gain; whatever the fine-tuned network does differently with
  blur is not visible in the frozen features. This weakens the "easier matching" explanation of H8 but does not test
  its main claim (that the gain needs same-run training neighbours) → GPU test (d).

## Step 8 — H8 (d) GPU test, queued (protocol fixed BEFORE any result)
`run_gpu.sh` (log `gpu/run_gpu.log`): same E3 protocol (paper_protocol_cv.py, ResNet18, 100 epochs, seeds 0 1 2, views,
best-val), d0 vs d5 (sigma_y 2.103604 px = E3 d=5), only the grouping changes:
  G1 tilt-corrected, 5-fold grouped by run_id (folds 15-16 train / 2 val / 4-5 test runs)
  G3 tilt-corrected, train seed0 track (13 runs + 1 val run) → test permuted held-out track (8 runs)
  G2 uncorrected, 5-fold grouped by run_id
Launched while GPU_HOLD existed (gimbal-experiment captures at location C running): the launcher waits until GPU_HOLD is
gone and no capture process matches before starting each run; paper_protocol_cv.py's own guard checks every epoch.
Decision rule (fixed now): H8 is supported as the main cause if Δ(d5 − d0) under run-grouped folds has a cluster-bootstrap
CI that includes 0 AND its point estimate is less than half the E3 gain (|Δ| < 0.015); H8 is rejected as the main cause
if the CI excludes 0 with Δ ≤ −0.02. Anything in between = partial / inconclusive.

## Step 9 — no-image label-autocorrelation baseline on the E3 folds (CPU)
Script `scripts/a8_leak_baseline.py` → `a8_leak_baseline.json`. Predict = mean Mz of the fold's training samples of the
same run within 0.5 m (fallback: training mean; available for 89 % / 91 % of test samples). No image at all.
| | uncorrected RMSE [CI] | − leak baseline [CI] | tilt-corrected RMSE [CI] | − leak baseline [CI] |
|---|---|---|---|---|
| constant | 0.676 [0.625, 0.727] | +0.383 [+0.339, +0.430] | 0.695 [0.646, 0.743] | +0.411 [+0.361, +0.456] |
| leak baseline (no image) | 0.292 [0.262, 0.320] | 0 | 0.284 [0.256, 0.311] | 0 |
| ResNet18 d0 | 0.359 [0.327, 0.392] | +0.067 [+0.035, +0.100] | 0.314 [0.290, 0.337] | +0.030 [+0.009, +0.050] |
| ResNet18 d5 | 0.326 [0.299, 0.354] | +0.034 [+0.005, +0.062] | 0.286 [0.261, 0.308] | +0.001 [−0.020, +0.022] |
- Under protocol P (5-fold by patch_id) a baseline that never looks at an image beats the drone ResNet18; blur moves
  the ResNet towards (tilt: onto) this baseline. Consequence beyond E3: every protocol-P number (E1 Table I "P") is
  measured on a split where the adjacent same-run labels are available in training; P results must be read with this
  baseline beside them. (Not re-evaluated here; flagged.)
- Provenance check: HEAD 6274358. paper_protocol_cv.py source sha256 now b478264719da4fe6… = the version that ran
  E3 tilt-corrected (commit ecfc8a1); E3 uncorrected ran aa42682e… (commit 7a49b60). Diff 1bb7c14..b9178d7 only adds
  an optional keep_state return (used by paper_final_train.py) → training protocol identical for the Step 8 runs.
- 2026-10-03 ~17:55 UTC: GPU_HOLD present (gimbal-experiment captures, location C then A); queue waiting.
- 2026-10-03 22:02 UTC the capture queue finished; the session was then paused (account usage limit). 2026-10-04
  ~05:45 UTC: coordinator confirmed GPU_HOLD removed (E5 recordings done). The launcher started G1 d00 at ~05:50 UTC
  after a few minutes of extra waiting: my own diagnostic shell commands contained the capture-pattern text and matched
  the launcher's pgrep (the known fail-safe false positive, knowledge base evaluation.md). No effect on results.

## Step 10 — H8 (d) result (2026-10-06; runs finished 2026-10-04 08:35 UTC, report regenerated now)
The first `gpu/H8d_REPORT.md` was written at 01:49 UTC, before the runs ended, so it held only the two reference rows.
Re-run of `scripts/g_report.py` (ros2_env python, cluster bootstrap by run, 5000) on the six finished runs:

| split | constant | surface oracle | ResNet d0 | ResNet d5 | d5 − d0 [CI] |
|---|---|---|---|---|---|
| G1 tilt, 5-fold by run | 0.696 | 0.463 | 0.436 | 0.426 | −0.0101 [−0.0184, −0.0018] |
| G2 uncorr, 5-fold by run | 0.678 | 0.462 | 0.426 | 0.429 | +0.0026 [−0.0041, +0.0089] |
| G3 tilt, seed0 track → held-out | 0.672 | 0.442 | 0.444 | 0.461 | +0.0173 [−0.0127, +0.0462] |
| E3 tilt, 5-fold by patch (ref.) | 0.695 | 0.462 | 0.314 | 0.286 | −0.0285 [−0.0352, −0.0216] |
| E3 uncorr, 5-fold by patch (ref.) | 0.676 | 0.460 | 0.359 | 0.326 | −0.0327 [−0.0458, −0.0195] |

**Pre-registered decision (Step 8 rule, applied unedited):**
- G2: CI includes 0 and |Δ| < 0.015 → **H8 supported**.
- G1: CI excludes 0, but Δ = −0.010 is not ≤ −0.02 → **partial**.
- G3: CI includes 0, but |Δ| = 0.017 > 0.015 → **inconclusive**. The point estimate is in the paper's direction (blur
  hurts); it is not reliable.

**Reading.** The E3 "blur helps" result (−0.03) shrinks to −0.010 / +0.003 / +0.017 once no test patch has a same-run
neighbour in training. So the blur gain comes mostly from the protocol-P neighbour leak (Step 9), not from blur being
useful. Paper Fig. 4 is therefore **not contradicted** under a leak-free split. It is not confirmed either: G3 is
inconclusive.

**Wider finding, which matters beyond blur:** without same-run neighbours the drone ResNet18 is about as good as a
surface-type oracle:
- d0 − oracle: G2 −0.035 [−0.073, +0.001]; G3 +0.002 [−0.029, +0.036].
- Within-surface Spearman ρ ≈ 0 on smooth, gravel and rock (G2 −0.01 to 0.08; G3 −0.10 to 0.06). Only the strip
  boundary carries real ranking (ρ ≈ 0.5).

The model learns *which surface* a patch is, not the variation inside a surface. Protocol-P numbers (patch-level
5-fold) are inflated by the neighbour leak and must be reported next to the leak baseline. Protocol S (leave one
location out) and the map / drive tests are the leak-free evidence.

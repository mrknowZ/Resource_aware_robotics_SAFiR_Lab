# Do frozen DINO features contain terrain information the regression head fails to use?

> **Interpretation correction:** see [current issue resolution](../../docs/status/ISSUE_RESOLUTION_20260921.md). Absence of significance is not proof of no skill; adjacent overlapping windows do not establish a repeatability ceiling; nonlinear encoders can create linear separability. Historical numerical outputs below are unchanged. Clock alignment and planar geometry remain additional unresolved validity assumptions.

Dataset: `results/20260921_dataset_rebuild_corrected/dataset/dataset.json`, 167 samples,
9 runs (sizes 5, 25, 42, 18, 16, 13, 14, 19, 15), target `Mz` (log1p acceleration band
power). Scripts and cached features live alongside this file:
`extract_features.py`, `probe.py`, `collapse_check.py`, `features/*.npy`,
`regression_results.json`, `classification_results.json`, `collapse_results.json`.

All CV below is **run-level leave-one-run-out (LORO)**, matching the protocol already
established in `scripts/loro_cv.py`: the held-out run rotates over all 9 runs so every
one of the 167 samples is tested exactly once; **pooled out-of-fold** is the headline
number, computed by concatenating predictions from all 9 folds and scoring once. Ridge
fit and Spearman are imported unmodified from `scripts/colour_ridge_baseline.py`.
Regularization strength (alpha, grid 1e-4..1e6) is selected per fold on a rotating
validation run, never on the test run.

## 1. Feature extraction

Frozen backbones loaded via the existing `ml/dinov2/features.py` / `ml/dinov3/features.py`
loaders (same cached checkpoints, same ImageNet preprocessing), never fine-tuned. For
every one of 167 patches, extracted CLS token and mean-pooled patch tokens:

| feature | dim | source |
|---|---|---|
| `dino2_cls` | 384 | DINOv2 ViT-S/14, `x_norm_clstoken` |
| `dino2_mean` | 384 | DINOv2 ViT-S/14, mean of `x_norm_patchtokens` (256 tokens, 224px input) |
| `dino3_cls` | 384 | DINOv3 ViT-S/16, `last_hidden_state[:,0]` |
| `dino3_mean` | 384 | DINOv3 ViT-S/16, mean of patch tokens (196 tokens, after dropping CLS + 4 register tokens) |
| `colour7` | 7 | mean R/G/B, greenness, brightness, colour spread, greyscale std (control, from established context) |
| `raw_pixels192` | 192 | 8x8x3 bilinear-downsampled RGB, flattened (control) |

`dino2_concat` / `dino3_concat` (768-d, CLS+mean concatenated) are also reported.
n=167 for every feature set; extraction cached once to `.npy`, ~15s on the RTX PRO 6000.

## 2. Linear probe for Mz (ridge, pooled out-of-fold Spearman, LORO over 9 runs)

| feature set | dim | **pooled rho** | fold mean +- std | fold range |
|---|---:|---:|---:|---:|
| dino2_cls | 384 | **+0.011** | +0.113 +- 0.321 | [-0.314, +0.605] |
| dino2_mean | 384 | **+0.077** | +0.089 +- 0.290 | [-0.300, +0.609] |
| dino2_concat | 768 | +0.077 | +0.103 +- 0.326 | [-0.406, +0.598] |
| dino3_cls | 384 | **+0.013** | +0.034 +- 0.368 | [-0.700, +0.521] |
| dino3_mean | 384 | **+0.184** | +0.087 +- 0.372 | [-0.600, +0.604] |
| dino3_concat | 768 | +0.234 | +0.054 +- 0.347 | [-0.500, +0.560] |
| colour7 (control) | 7 | **+0.015** | -0.004 +- 0.321 | [-0.456, +0.444] |
| raw_pixels192 (control) | 192 | **-0.000** | +0.022 +- 0.418 | [-0.732, +0.600] |

**This does not replicate the previously reported colour-ridge headline of rho=+0.417 (or
+0.310/+0.347 in other quoted versions).** I reran `scripts/colour_ridge_baseline.py`
unmodified against this dataset's own fixed train/val/test split (2 held-out runs,
n_test=37) and reproduced **rho=+0.309**, consistent with the established numbers — so
the single-split result itself is real and reproducible. But under full 9-way LORO
rotation, colour7's pooled rho collapses to +0.015, and its **per-fold rho swings from
-0.456 to +0.444** depending on which run is held out (see `regression_results.json`).
The +0.3-to-0.4 headline was one lucky (or unlucky) 2-run test split; it sits well
inside the fold-to-fold spread rather than outside it.

**The same instability affects every feature set, DINO included.** No feature set —
DINO, colour, or raw pixels — produces a pooled rho that is large relative to its own
fold-to-fold std (all stds are 0.29-0.42, i.e. larger than every pooled point estimate
except dino3_concat, which itself is inside dino3's own fold spread). dino3_mean/concat
nominally rank highest (+0.18/+0.23), but per-fold rho for dino3_mean ranges from -0.600
to +0.604 — a difference of >1.0 in rho depending on which single run (of 9) is held
out. **None of these differences are distinguishable from fold-to-fold noise at n=167,
9 folds.** Verdict on Q2: the regression signal for Mz is not robustly present in any
of these representations under an honest run-rotated evaluation; the only previously
"established" positive number (colour, rho~0.3-0.4) was a single-split artifact.

## 3. Vegetation-class probe (KEY DIAGNOSTIC): can DINO linearly separate greenness class?

Label: greenness = mean_g - (mean_r+mean_b)/2, split at the dataset-wide median
(computed once over all 167 patches, not per fold; it is a proxy label derived from
pixels, not from Mz). n_pos=83, n_neg=84. Classifier: ridge regression onto a +-1
target, thresholded at 0 (linear least-squares classifier, reusing the same `ridge_fit`
helper); alpha selected per fold on accuracy over the rotating validation run. AUC uses
the Mann-Whitney rank formula (no sklearn dependency). One run (`20260920_203501`,
n=18) is 100% single-class, so its per-fold AUC is undefined (excluded from the
fold-average AUC, but its 18 samples still contribute to the pooled numbers).

| feature set | dim | **pooled accuracy** | **pooled AUC** | fold acc mean+-std | fold AUC mean+-std |
|---|---:|---:|---:|---:|---:|
| dino2_cls | 384 | 0.527 | 0.639 | 0.541 +- 0.251 | 0.580 +- 0.235 |
| dino2_mean | 384 | 0.515 | 0.612 | 0.538 +- 0.278 | 0.518 +- 0.335 |
| dino2_concat | 768 | 0.503 | 0.593 | 0.529 +- 0.265 | 0.508 +- 0.325 |
| dino3_cls | 384 | 0.521 | 0.538 | 0.552 +- 0.220 | 0.599 +- 0.301 |
| dino3_mean | 384 | **0.587** | **0.644** | 0.587 +- 0.217 | 0.653 +- 0.218 |
| dino3_concat | 768 | 0.539 | 0.654 | 0.533 +- 0.238 | 0.605 +- 0.292 |
| colour7 (control) | 7 | **0.826** | **0.946** | 0.841 +- 0.092 | 0.918 +- 0.162 |
| raw_pixels192 (control) | 192 | **0.826** | **0.872** | 0.826 +- 0.074 | 0.802 +- 0.202 |

Sanity check on the pipeline: colour7's near-perfect separation (acc 0.83, AUC 0.95) is
expected and not interesting on its own — greenness (the label) is literally one of
colour7's 7 inputs, so this mainly confirms the ridge-classifier + LORO harness works
correctly.

**The DINO numbers are the interesting result.** All six DINO variants (both backbones,
CLS or mean-pooled, alone or concatenated) land in **0.50-0.59 accuracy / 0.54-0.65
AUC** — barely, and inconsistently, above chance (0.5/0.5), and **substantially below
both controls**, including the 192-dim raw-pixel downsample (0.826/0.872), which is a
far cruder, purely-photometric representation than a pretrained ViT. Fold-level AUCs for
DINO swing across the full range **from 0.0 to 1.0** run to run (e.g. dino2_cls:
0.25, 0.77, 0.62, [undefined], 0.25, 0.50, 0.62, 0.63, 1.00) — several folds score
*below* chance. dino3_mean is the best-behaved DINO variant (fold AUC 0.653 +- 0.218,
the smallest spread of the six) but is still ~25-30 points of AUC below the pixel-level
controls and its own fold std nearly matches the size of its mean advantage over 0.5.

Per the task's diagnostic logic: **DINO features cannot reliably separate vegetation
from pavement class in these 64x64 patches under linear probing.** Since a
plain 8x8 RGB downsample can do this job at 0.87 AUC and DINO tops out around 0.65 with
huge fold variance, the bottleneck is not "linear head can't find the vegetation
signal" — it is that the signal is disproportionately attenuated in DINO's frozen
representation relative to what a trivial photometric encoding retains at this
resolution. This is consistent with DINO's self-supervised training recipe including
aggressive colour-jitter augmentation, which explicitly teaches the network to be
invariant to exactly this kind of global colour-channel signal.

## 4. Dimensionality / collapse check

Three image sets, same extraction pipeline, computed in `collapse_check.py`:

- **original_patches**: the 167 dataset patches (n=167).
- **colour_shifted**: the same 167 patches, each given one strong synthetic colour
  shift (random per-channel gain in [0.4,1.8], bias in [-0.25,0.25], random RGB
  channel permutation) — same spatial/luminance content, deliberately large injected
  colour diversity.
- **diverse_real_crops**: 167 crops (of 680 candidates) drawn from 10 unrelated,
  already-on-disk, full-resolution Cesium capture frames — the 8
  1280x1280 nadir/oblique frames under `results/20260921_homography_alignment_check/`
  plus the 2 1920x1080 Sherbrooke aerial/oblique screenshots under
  `docs/diagrams/cesium_step3/` (same render pipeline, far more scene content: roads,
  buildings, shadows, vegetation edges) — an offline, no-network "ordinary photograph"
  sanity baseline.

| feature | image set | top-5 PCA cumulative var | mean pairwise cosine | std |
|---|---|---:|---:|---:|
| dino2_cls  | original_patches    | 0.478 | **0.698** | 0.109 |
| dino2_cls  | colour_shifted      | 0.529 | 0.618 | 0.129 |
| dino2_cls  | diverse_real_crops  | 0.480 | **0.456** | 0.223 |
| dino2_mean | original_patches    | 0.478 | **0.663** | 0.114 |
| dino2_mean | colour_shifted      | 0.541 | 0.641 | 0.128 |
| dino2_mean | diverse_real_crops  | 0.482 | **0.487** | 0.195 |
| dino3_cls  | original_patches    | 0.480 | **0.704** | 0.107 |
| dino3_cls  | colour_shifted      | 0.541 | 0.599 | 0.137 |
| dino3_cls  | diverse_real_crops  | 0.523 | **0.473** | 0.246 |
| dino3_mean | original_patches    | 0.479 | **0.760** | 0.083 |
| dino3_mean | colour_shifted      | 0.545 | 0.724 | 0.105 |
| dino3_mean | diverse_real_crops  | 0.513 | **0.622** | 0.153 |

(context only, not directly comparable in scale — see caveat below)

| feature | image set | top-5 PCA cumulative var | mean pairwise cosine |
|---|---|---:|---:|
| colour7 | original_patches | 1.000 | 0.997 |
| raw_pixels192 | original_patches | 0.954 | 0.991 |

Top-5 PCA cumulative variance is fairly flat across all three image sets (~0.48-0.55)
and is not a very discriminating collapse signal here — with n=167 and dim=384, the top
few components dominate regardless of real content diversity. **Mean pairwise cosine
similarity is the more interpretable number**: original_patches sit at 0.66-0.76
across all four DINO features, meaningfully higher (more self-similar / more collapsed)
than diverse_real_crops at 0.46-0.62 drawn from genuinely different scene content on
the same rendering pipeline. That gap (roughly 0.15-0.20 cosine, largest for dino3_mean)
is the actual, interpretable evidence of collapse: **the 167 patches occupy a
noticeably narrower cone of DINO's representation space than ordinary scene variety
would.**

The colour_shifted set is informative in a different way: injecting a strong synthetic
colour/channel-permutation shift onto the *same* spatial content drops cosine similarity
from 0.66-0.76 down to 0.60-0.72 — a real but much smaller effect than swapping in
actually different scene content (down to 0.46-0.62). So DINO is not perfectly
colour-invariant (colour shift does spread the embeddings out somewhat, consistent with
point 3's classifiers being weakly above chance rather than exactly at chance), but the
spread it produces is smaller than what real content diversity produces, and — per
point 3 — the residual colour sensitivity that does survive is not enough to reliably
predict the greenness-based class.

Caveat on colour7/raw_pixels192: their cosine similarities (0.99+) are not comparable to
DINO's and should not be read as "more collapsed than DINO." Both are small,
always-positive-valued vectors (pixel intensities, colour means all in [0,1]), so any
two such vectors point in a similar direction almost by construction — cosine similarity
is dominated by the shared sign structure, not by genuine representational similarity.
They are included only as a numerical reference point, not as an apples-to-apples
collapse comparison.

## Summary

**(a) Pooled out-of-fold Spearman for Mz, LORO over 9 runs, n=167:**
best DINO variant (dino3_concat) +0.234, colour7 control +0.015, raw-pixel control
-0.000. All are inside each other's fold-to-fold spread (std 0.29-0.42 across the
board); none is a real, reproducible effect at this sample size. Critically, the
previously-quoted colour-ridge headline (+0.417 in the task brief, +0.309 reproduced
here on the original fixed split) also does **not** replicate once the held-out run is
rotated (+0.015 pooled) — it was a single-split artifact, not a robust colour->Mz
relationship.

**(b) Vegetation-class probe — can DINO see terrain class at all:** weakly, not
reliably. Best DINO variant (dino3_mean) reaches 0.587 accuracy / 0.644 AUC pooled,
barely above chance and with fold AUC swinging from 0.0 to 1.0 run-to-run. A trivial
8x8-pixel downsample control reaches 0.826 accuracy / 0.872 AUC on the identical task
and protocol — DINO is markedly *worse* than raw pixels at this specific,
colour-defined discrimination.

**(c) Feature-collapse numbers:** mean pairwise cosine similarity on the 167 patches is
0.66-0.76 across all four DINO features, vs 0.46-0.62 for real scene-diverse crops
drawn from the same renderer (an offline sanity baseline, no network fetch) — a
genuine, if moderate, collapse relative to normal content diversity. Top-5 PCA
explained variance (~0.48-0.55) is roughly the same across original, colour-shifted,
and diverse sets, so it is not the useful indicator here; cosine similarity is.

**(d) Verdict:** the evidence points to the terrain signal being **substantially
attenuated in DINO's frozen features relative to what raw pixels retain**, not simply
"present but unused by the head." Two lines of evidence converge: (1) DINO's linear
probe for the *easy*, colour-defined vegetation class underperforms a 192-dim raw-pixel
control by ~20-25 points of accuracy/AUC under an identical protocol — if the class
signal survived intact in DINO's embedding, a linear probe should find it at least as
well as it finds it in raw pixels, since linear separability can only be destroyed, not
created, by a fixed nonlinear encoder followed by a linear readout of a *simpler*
target; and (2) DINO's embeddings of these patches occupy a visibly narrower region of
representation space (cosine ~0.7) than genuinely diverse same-renderer content (cosine
~0.5). Both point the same direction: the bottleneck is upstream of the regression
head, in what the frozen DINO backbone keeps versus discards at this resolution and
texture level — plausibly explained by DINO's colour-jitter-heavy pretraining recipe
making it partially invariant to exactly the channel-mean signal this greenness proxy
(and, per the established context, the actual Mz correlation) depends on. Given that,
the Mz regression result itself (b) should be read cautiously: with no feature set
clearing its own fold-to-fold noise floor, this dataset (n=167, 9 runs, fold sizes
5-42) is likely underpowered to resolve a real DINO-vs-colour difference for Mz either
way; the class-probe result (a) is the more decisive piece of evidence because its
control comparison (raw pixels) is not swamped by the same run-to-run label noise.

**Flag as inconclusive:** the Mz regression comparison (point b/summary a) is noisy
enough — every feature set's fold std exceeds its own pooled point estimate — that "DINO
beats/loses to colour on Mz" cannot be asserted either way from this dataset. The
vegetation-class result is the one on firmer ground (colour7 and raw_pixels192 controls
both clear 0.8+ accuracy consistently across folds, showing the task itself is learnable
with the right features; DINO's shortfall against that same protocol is the real
signal).

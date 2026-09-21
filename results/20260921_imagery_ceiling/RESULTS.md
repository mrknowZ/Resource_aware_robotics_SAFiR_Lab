# Information ceiling of the aerial imagery for predicting Mz

Date: 2026-09-21. Offline analysis only — no simulator, no AirSim RPC, no capture.

Dataset: `results/20260921_dataset_rebuild_corrected/dataset/dataset.json`, 167
samples, 9 runs (5–42 samples/run), run-level splits. Builds on
`results/20260921_aerial_imagery_has_no_signal/RESULTS.md` (Cesium tiles carry
almost no texture at this scale) and `scripts/colour_ridge_baseline.py` (7-feature
colour ridge, single fixed split, rho = +0.417 quoted in the task brief; this
repo's own copy of that script reproduces **+0.309** on the current dataset —
see "Protocol mismatch" below for why the two single-split numbers differ and
why neither is the number to trust).

## Method

**Protocol.** Every result below except the "fixed-split" cross-checks uses
run-level leave-one-run-out (LORO) rotating holdout: for each of the 9 runs in
turn it is the test fold, the next run (sorted by id) is the validation fold
(used only to pick the ridge alpha from a log-spaced grid, exactly as
`scripts/colour_ridge_baseline.py` does), and the remaining 7 runs are train.
Every sample is tested exactly once; **pooled Spearman** is computed on the
concatenation of all 9 out-of-fold predictions. This is the rotation used by
`scripts/loro_cv.py`. It was cross-checked directly: running
`scripts/colour_ridge_baseline.py` by hand on the fold-0 split
(test=20260920_195541 n=5, val=20260920_201216 n=25, train=137) reproduces this
investigation's own fold-0 result exactly (alpha=0.1, n_train=137, n_test=5,
spearman=+0.100 both ways).

**Ridge and Spearman** are the closed-form formulas from
`scripts/colour_ridge_baseline.py`, copied (not re-derived) into
`results/20260921_imagery_ceiling/scripts/lib.py`.

**Fold sizes are small and uneven** (5–42 test samples per fold; median 16).
Spearman on n=5 can only take a handful of discrete values, so per-fold rho is
intrinsically noisy. Every table below reports **n, pooled rho, and the
fold-to-fold spread (std, min, max)** — read the spread before the point
estimate. With 9 runs the effective number of independent units is 9, not 167:
samples inside one run share lighting, terrain patch and drone height, so
"n=167" overstates the independence of the evidence. Treat every rho below
that sits inside its own fold-to-fold range as **not distinguishable from
zero**.

Scripts: `results/20260921_imagery_ceiling/scripts/{lib,features,part1_resolution,part2_colorspace_texture,part3_bigger_crops,fixed_split_check}.py`.
Raw JSON: `results/20260921_imagery_ceiling/data/*.json`.

---

## Part 1 — Resolution ablation (the central experiment)

The 64×64 patches were degraded with a **box (area-average) filter** —
the correct simulator of "fewer sensor pixels" because each output pixel is
the mean of the source pixels it covers, so 1×1 is exactly the whole-patch
mean colour. The same 7 colour features (`mean_r, mean_g, mean_b, greenness,
brightness, colour_spread, overall_std`) were recomputed at each resolution
and scored under LORO.

Because `mean_r/g/b`, `greenness`, `brightness`, `colour_spread` are already
whole-image means, box-filter downsampling leaves them essentially unchanged
at any resolution; only `overall_std` (spatial variation captured *within*
that resolution's pixel grid) actually changes, shrinking to exactly 0 at
1×1. So this ablation isolates, cleanly, how much the ridge model leans on
spatial structure versus a single average colour.

| resolution | pooled rho (n=167) | fold mean | fold std | fold range |
|---|---|---|---|---|
| 64×64 (native) | **+0.012** | −0.004 | 0.321 | [−0.456, +0.444] |
| 32×32 | +0.013 | −0.007 | 0.325 | [−0.476, +0.444] |
| 16×16 | +0.015 | −0.007 | 0.319 | [−0.456, +0.446] |
| 8×8 | +0.009 | −0.009 | 0.329 | [−0.515, +0.412] |
| 4×4 | +0.047 | −0.011 | 0.322 | [−0.441, +0.500] |
| 2×2 | +0.061 | −0.044 | 0.308 | [−0.423, +0.404] |
| **1×1 (mean colour only)** | **+0.033** | +0.008 | 0.311 | [−0.525, +0.430] |

**1×1 vs 64×64: +0.033 vs +0.012.** The single-pixel mean-colour model scores
*at least as well* as the full 64×64 patch — nominally slightly higher — and
every resolution in between sits in the same ±0.06 band, all comfortably
inside one fold standard deviation (~0.31–0.33) of every other resolution.
There is no monotonic trend with resolution in either direction. **The
resolution ablation confirms the task's stated hypothesis: this imagery
contributes about one bit of terrain-class colour and nothing spatial.**
Losing 63 of the 64×64 patch's 4096 pixels costs nothing measurable.

Per-fold detail for the two endpoints (n_test per fold, rho):

| fold | test run | n_test | rho @ 64×64 | rho @ 1×1 |
|---|---|---|---|---|
| 0 | 20260920_195541 | 5 | +0.100 | +0.200 |
| 1 | 20260920_201216 | 25 | +0.003 | +0.006 |
| 2 | 20260920_202904 | 42 | +0.347 | +0.387 |
| 3 | 20260920_203501 | 18 | +0.131 | +0.042 |
| 4 | 20260920_204311 | 16 | −0.450 | −0.308 |
| 5 | 20260920_205044 | 13 | −0.456 | −0.313 |
| 6 | 20260920_205724 | 14 | −0.358 | −0.525 |
| 7 | 20260920_210552 | 19 | +0.444 | +0.430 |
| 8 | 20260921_024528 | 15 | +0.204 | +0.154 |

The two columns track each other almost exactly fold-by-fold — further
evidence that whatever weak, noisy signal the ridge extracts at 64×64 is
already present in the mean colour alone.

---

## Part 2 — Colour space and texture families

Each family scored **alone**, on the native 64×64 patch, under the same LORO
protocol; then colour7 + each family, to see if it adds anything on top of
the baseline; then everything combined.

| feature family | # features | pooled rho (n=167) | fold std | fold range |
|---|---|---|---|---|
| colour7 (baseline) | 7 | +0.012 | 0.321 | [−0.456, +0.444] |
| HSV (circular hue + sat/val stats) | 6 | +0.026 | 0.311 | [−0.489, +0.437] |
| Lab (L\*a\*b\* means/stds) | 6 | −0.013 | 0.386 | [−0.500, +0.556] |
| gradient magnitude (mean/std) | 2 | −0.004 | 0.343 | [−0.700, +0.471] |
| LBP histogram (uniform, P=8 R=1) | 10 | +0.043 | 0.411 | [−0.644, +0.611] |
| FFT radial band energies (4 bands) | 4 | −0.028 | 0.209 | [−0.321, +0.300] |
| colour7 + HSV | 13 | **+0.119** | 0.253 | [−0.478, +0.442] |
| colour7 + Lab | 13 | +0.023 | 0.335 | [−0.474, +0.451] |
| colour7 + gradient | 9 | +0.026 | 0.296 | [−0.555, +0.360] |
| colour7 + LBP | 17 | +0.038 | 0.413 | [−0.767, +0.484] |
| colour7 + FFT | 11 | +0.043 | 0.304 | [−0.467, +0.412] |
| all families combined | 35 | +0.056 | 0.334 | [−0.560, +0.435] |

**No family beats colour7 in a way that means anything.** Every single-family
pooled rho is within noise of 0 (|rho| ≤ fold std in all six rows). The
best-looking combination, colour7+HSV at +0.119, is still well under its own
fold std of 0.253 and its fold range straddles zero by a wide margin — not a
real effect, just the best of several similarly-sized coin flips. Adding
texture families (gradient, LBP, FFT) never moves pooled rho past +0.06 above
baseline in any combination, and often makes it worse (colour7+LBP fold range
widens to [−0.767, +0.484], i.e. *more* unstable, not more predictive). This
matches Part 1: there is no exploitable texture in this imagery, in any colour
space or texture statistic tried.

---

## Part 3 — Bigger crops from the source frames

Re-extracted directly from the 1280×1280 nadir source frames using
`ml.aerial_features.pipeline.aligned_patch` (the exact function that produced
the shipped 64×64/2 m patches — verified byte-identical against the dataset's
own patches for the same image/homography/pose/2 m/64 px inputs before running
anything new) at larger ground extents and 128×128 pixels, centred on the same
robot pose as the original patch.

**Footprint is not a fixed 11.55 m.** The per-image `world_to_pixel` scale
varies across this dataset's runs from 50.0 to 111.4 px/m, i.e. a full-frame
footprint from 11.49 m up to 25.59 m (drone altitude was not constant across
runs). Even so, because the robot is frequently off-centre in frame (the drone
follower does not always sit directly overhead), a **direct per-sample
bisection search for the largest square crop that stays inside calibrated
image support** found:

| percentile | max feasible extent |
|---|---|
| p0 (min) | 2.11 m |
| p10 | 2.37 m |
| p25 | 2.89 m |
| median | 3.66 m |
| p75 | 5.46 m |
| p90 | 8.05 m |
| p100 (max, any sample) | 11.15 m |

No sample in the dataset supports a 16 m crop — the largest feasible extent
found for *any* of the 167 samples is 11.15 m. Survival counts at each
attempted extent (128×128 px, except the 64 px sanity check):

| extent | pixels | survived | n runs represented | colour7 pooled rho | fold std | fold range |
|---|---|---|---|---|---|---|
| 2 m (sanity check) | 64 | 167 / 167 | 9 / 9 | +0.012 | 0.321 | [−0.456, +0.444] |
| 2 m | 128 | 166 / 167 | 9 / 9 | +0.004 | 0.313 | [−0.456, +0.444] |
| 4 m | 128 | 69 / 167 | 8 / 9 | −0.054 | 0.610 | [−1.000, +1.000] |
| 6 m | 128 | 32 / 167 | 7 / 9 | −0.153 | 0.439 | [−1.000, +0.121] |
| 8 m | 128 | 12 / 167 | 5 / 9 | −0.371 | 0.404 | [−0.036, +1.000] |
| 16 m | 128 | **0 / 167** | 0 / 9 | — | — | — |

("all families combined" at each extent: 2m/64px +0.056, 2m/128px +0.028,
4m/128px +0.033, 6m/128px +0.034, 8m/128px −0.329 — same pattern, no signal,
noisier as n shrinks.)

The 2 m sanity check at 128×128 (+0.004, n=166) versus the original 64×64
pipeline (+0.012, n=167) shows that **sampling the same 2 m footprint at 4×
the pixel count changes nothing** — consistent with Part 1's finding that
resolution is not the bottleneck.

The 4/6/8 m rows are **not usable evidence of anything**, in either direction.
n drops to 69, 32, and 12; runs represented drops to 8, 7, and 5 of 9 (at 8 m,
four whole runs contribute zero samples); per-fold n gets as low as 1–2,
which is why fold spearman saturates at exactly ±1.000 in several folds (a
mathematical artifact of tiny n, not a strong correlation) and why colour7's
pooled rho swings to −0.371 at 8 m with a fold range of [−0.036, +1.000] — the
"−0.371" and the "+1.000" are both noise from the same n=12 experiment, not a
trend. **16 m is not an ablation result, it is zero data**: every one of the
167 attempted extractions failed calibrated-support ("patch outside
calibrated image support"), confirmed independently by the bisection search
above (max feasible extent across the whole dataset is 11.15 m).

**Bigger crops are underpowered to the point of being uninformative here.**
The honest reading of Part 3 is: (a) more pixels at the same footprint (2 m,
64→128 px) buys nothing, matching Part 1/2; (b) whether more ground context
(4–8 m) would help cannot be answered from this dataset without recollecting
flights that keep the robot centred in frame at those altitudes — the current
captures simply do not contain enough calibrated-support samples at those
extents to test the question.

---

## Part 4 — Honest ceiling

Across every feature set and extent tried under the LORO protocol (the
trustworthy, run-independent one), pooled out-of-fold Spearman never leaves a
narrow, noisy band:

| best-looking configuration (LORO) | pooled rho | n | fold std |
|---|---|---|---|
| colour7 + HSV, 64×64 native | +0.119 | 167 | 0.253 |
| all families combined, 64×64 native | +0.056 | 167 | 0.334 |
| 1×1 mean colour | +0.033 | 167 | 0.311 |
| colour7, 64×64 native (established baseline feature set) | +0.012 | 167 | 0.321 |

**Nothing tried exceeds +0.417 under the LORO protocol** — the best result
(+0.119) is roughly a quarter of it, and even that best result is well inside
one fold standard deviation of zero.

### Protocol mismatch, stated plainly

The task brief's +0.417 (and this session's reproduction of +0.309 for the
same colour7 features on the current dataset) come from a **single fixed
train/val/test split** — one pair of held-out runs (37 test samples), not a
rotation over all 9. That single-split protocol is fragile at this sample
size: running the other feature families through the *same* single-split
protocol (`results/20260921_imagery_ceiling/scripts/fixed_split_check.py`)
gives:

| feature set (single fixed split, n_test=37) | spearman |
|---|---|
| colour7 | +0.309 |
| HSV | +0.388 |
| Lab | +0.299 |
| gradient | +0.082 |
| LBP | **+0.515** |
| FFT | −0.162 |
| colour7 + LBP | +0.441 |
| all families combined | **+0.527** |

Two of these (LBP alone, all-combined) *do* exceed +0.417 — but the same
feature sets score **+0.043** (LBP) and **+0.056** (all-combined) under LORO,
both squarely inside their fold-to-fold noise band. The single-split number is
not a ceiling; it is one 37-sample draw, and Part 1's fold table shows
individual LORO folds swinging from −0.456 to +0.444 on the *same* feature set
— a range wider than 0.417 in both directions. **+0.417 (and +0.527) sit
inside the fold-to-fold noise of this dataset, not above it.** Quoting a
single split's rho as "the ceiling" would be over-claiming; the honest ceiling
statement is the LORO one above.

### Bottom line

- The imagery's information ceiling for predicting Mz, measured honestly
  (pooled out-of-fold Spearman, every run held out exactly once, n=167 over 9
  runs), is **≈ 0.01–0.12** depending on feature set — indistinguishable from
  zero given a fold-to-fold spread of 0.25–0.4.
- **1×1 mean colour matches 64×64 full-resolution.** The imagery carries
  approximately one bit of terrain-class colour and no usable spatial
  structure, exactly as the central hypothesis predicted.
- **No colour space or texture family beats the 7-colour baseline** by more
  than noise; texture families (gradient, LBP, FFT) are individually worse
  than or equal to colour7 and do not rescue it in combination.
- **Bigger ground context cannot be evaluated from this dataset**: 8 m crops
  survive on only 12/167 samples from 5/9 runs, and 16 m survives on zero —
  the largest crop supported by any sample's calibrated image region is
  11.15 m. This is a data-collection gap, not a negative result about
  context.
- **This experiment is underpowered at n=167 / 9 runs** for detecting an
  effect the size of 0.417: the fold-to-fold spread (std ≈ 0.3, individual
  folds ranging beyond ±0.45) is itself larger than the effect being tested
  for, so no configuration tried here can be said to definitively rule out a
  true rho of, say, 0.15–0.2 — only that nothing tried demonstrates one.
  A materially larger, run-diverse dataset (more than 9 independent runs)
  would be needed to shrink that fold-to-fold spread enough to trust a point
  estimate at this magnitude.

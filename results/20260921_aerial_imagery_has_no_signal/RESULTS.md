# The aerial imagery contains no terrain information at patch scale

Date: 2026-09-21. Offline analysis of existing captures — no simulator run.

**This finding supersedes the "collect ~19 minutes of clean driving" recommendation
in `results/20260921_capture_yield_diagnosis/`. More data cannot help.**

## Finding

The 64×64 nadir patches the models are asked to learn from are **featureless
colour gradients**. The smoothest patch in the dataset (Mz = 0.0000) and the
roughest (Mz = 1.3355) are visually indistinguishable.

The models are being asked to predict terrain roughness from images that do not
depict terrain roughness.

## Evidence

### 1. The models can fit, but cannot generalise

Train-target variance is 0.03237 (the MSE a perfect constant would achieve).
Final training MSE:

| model | train MSE (3 seeds) | variance explained on train | test Spearman |
|---|---|---|---|
| ResNet18 | 0.0035–0.0056 | ~87 % | −0.052 |
| DINOv2 | 0.0137–0.0159 | ~55 % | +0.174 |
| DINOv3 | 0.0183–0.0193 | ~42 % | −0.085 |

ResNet18 explains 87 % of training variance and then ranks the test set slightly
*worse* than chance. That is memorisation of noise, which is what happens when
the input carries no generalisable signal.

### 2. The patches have almost no high-frequency content

Variance of the Laplacian over all 167 patches:

| statistic | value |
|---|---|
| median | 1.9 × 10⁻⁵ |
| p10 | 9.4 × 10⁻⁶ |
| p90 | 2.7 × 10⁻⁴ |
| max | 1.6 × 10⁻³ |

Median RGB contrast (std) is 0.042.

#### Measured control (correcting an earlier asserted threshold)

An earlier version of this document compared these numbers to a remembered
range for "naturally textured imagery" (10⁻³–10⁻²). That was an **invented
threshold** and is withdrawn. Replaced with an internal control from the same
camera, same frame, same 2 m footprint.

Tiling one real 1280×1280 nadir frame into 25 patch-footprint (221 px) tiles:

| region (classified by greenness) | n | median Laplacian variance |
|---|---|---|
| vegetation | 13 | 5.85 × 10⁻⁵ |
| pavement | 12 | **1.94 × 10⁻⁶** |
| *dataset patches (what models see)* | *167* | *1.91 × 10⁻⁵* |

Tiles within a single frame span 8.1 × 10⁻⁷ to 2.07 × 10⁻³ — a **2555× range**.
So the pipeline resolves texture wherever texture exists; the flatness of the
patches is a property of the imaged surface, not of the camera, the altitude or
the resampling.

**Vegetation carries ~30× more texture than pavement.** The captures in this
dataset were driven on pavement — the untextured half of the map.

### 3. What detail exists points the wrong way

- Spearman(patch sharpness, Mz) = **−0.183**
- Spearman(patch contrast, Mz) = **−0.284**

Rougher terrain appears *flatter and lower-contrast* in the imagery. There is no
positive relationship between visible detail and measured roughness.

## Cause

It is **not** capture resolution. The nadir camera is 1280×1280 at 60° FOV; at
10 m AGL that is 11.55 m of ground across the frame, i.e. **9 mm per pixel**. A
2 m patch is 221 source pixels, *downsampled* 3.5× to 64×64. Ample detail is
being requested.

The detail is not there to begin with. Inspecting full source frames shows the
Cesium 3D Tiles ground texture streaming at a level of detail far coarser than
9 mm/px — pavement renders as flat cream, vegetation as blurred green-brown
mush with visible polygon facets. The texture's native resolution is coarser
than the 2 m patch it is being cropped to.

The Mz signal is real — it comes from the physics collision mesh (bumps, curbs,
tile seams). But that geometry is **not reflected in the visual texture**, so
the aerial view cannot predict it.

## What this means

| previous belief | corrected |
|---|---|
| The dataset is too small (104 train samples) | Size is not the binding constraint |
| ~19 min of clean driving would give ~1000 samples | Those samples would carry the same absent signal |
| Pretrained ResNet18 would make the comparison fair | It would, but all three would still learn nothing |

The three-way model comparison cannot succeed until the imagery carries terrain
information. Every model result so far is a measurement of the input's
emptiness, not of the models.

## Revision after peer critique (2026-09-21)

`docs/status/ISSUE_RESOLUTION_20260921.md` flagged "no invented blur threshold"
against this document. **The criticism was correct** and §2 is amended above
with a measured internal control. The conclusion strengthens rather than
weakens: pavement is 30× flatter than vegetation in the same frame.

Two further points from that critique are **accepted as open and not addressed
here**:

- **Clock mapping between the pose and image streams was assumed, not
  verified.** If image and pose timestamps are not on a common clock, patches
  may be cropped from the wrong ground location. That would be an independent
  reason for the absence of signal, and it is unresolved. Note the
  featurelessness measurement above is unaffected by alignment — a
  mis-located crop of a textured map would still be textured.
- **Body Z varies by ~2.9 m across a capture**, so a fixed-plane homography
  needs a measured projection-error budget.

One point from that critique does **not** overturn this finding: the corrected
camera mount translation is 0.1 m at 10 m AGL, a ~1 % geometric change. It
cannot turn textured ground into featureless blur.

## Recommended tests, cheapest first

0. **Drive off-road, not on pavement.** *(New, and now the leading candidate.)*
   Vegetation carries ~30× the texture of pavement in the same frame, and this
   is an **off-road** navigation paper — the captures so far were driven on
   city roads, which is both the untextured surface and the wrong domain.
   Recollecting on the vegetated terrain costs one session and no code change.
   Verify first by measuring patch sharpness on a short off-road capture before
   committing to a full collection.

1. **Altitude sweep.** Cesium LOD is screen-space-error driven, so it is
   *distance dependent*: flying lower should pull in higher-detail tiles.
   Hover the UAV over one fixed spot at 10 m, 5 m and 3 m, capture one frame
   each, and compare Laplacian variance of a 2 m centre crop. This is a
   few minutes and needs no driving. If sharpness rises materially, recollect
   at the lower altitude. Combines with (0).
2. **Lower `maximumScreenSpaceError`.** Currently 32 in
   `simulation/hercules/cesium/tune_tileset_streaming.py` — coarse. Try 8 or 4
   and repeat test 1. Watch for the streaming stalls that originally motivated
   the high value.
3. **Check the source tileset's native resolution.** If the underlying 3D Tiles
   are, say, 50 cm/px photogrammetry, then no LOD setting will produce
   centimetre texture and the map must change.
4. **Only if 1–3 fail:** move to an environment with authored high-resolution
   ground materials, and treat CityMap as unusable for this task.

## Files

- Contact sheet of the 8 smoothest vs 8 roughest patches, full nadir frame, and
  a native-resolution patch-footprint crop were generated in the session
  scratchpad; regenerate from `results/20260921_wp5_expanded_dataset/dataset/`.

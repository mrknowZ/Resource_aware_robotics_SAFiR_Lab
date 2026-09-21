# Context window: a real gain for DINOv2, still short of a 7-feature linear model

> **RETRACTED 2026-09-21 — the rank-correlation figures below are single-split
> artefacts.** Every Spearman number in this document was measured on one
> held-out run. Under leave-one-run-out cross-validation over all 9 runs
> (`scripts/loro_cv.py`), the colour ridge scores pooled rho = **+0.012**, not
> +0.347 or +0.417, and per-fold rho ranges from **-0.456 to +0.444** with a
> standard deviation of 0.34 — larger than any effect claimed here. No model's
> 95% confidence interval excludes zero. The +0.347 figure is reproducible as
> **fold 2 alone**. Three independent computations agree on the pooled value
> (+0.012, +0.012, +0.015).
>
> What survives: the geometric corrections, the registration verification, and
> the descriptive observations about what the patches look like. What does not:
> any ranking of models, and the claim that a colour baseline beats deep
> features. See `results/20260921_SYNTHESIS.md`.

**Date:** 2026-09-21 · **Dataset:** `results/20260921_dataset_rebuild_corrected`
(167 samples, registration corrected, robot-free) · **Training:** RTX PRO 6000, CUDA

## The change

`ml/aerial_features/pipeline.py` gained `image_context_m`. The sampled image may
now cover more ground than the labelled patch, centred on the same point; the
label keeps using `patch_size_m`, so **widening the image does not widen the
label**. Motivation: at this tile resolution a 64x64 crop of exactly 2 m is a
nearly featureless blur, while terrain *class* is visible over several metres.

`context_2m_4m_6m.png` shows the effect: at 2 m the patches are pale and
featureless; at 6 m pavement edges, grass strips and kerbs are clearly visible.

## The result that matters: a matched control

Widening the image forces a larger robot clearance (the robot must stay out of a
bigger frame), which changes *which* samples survive. Comparing a 4 m dataset
against the 2 m dataset directly therefore confounds context with sample
selection. The 94 samples surviving at 4 m are a strict subset of those surviving
the same clearance at 2 m, so the control is exact: **identical 94 samples,
identical run-level splits, only the image width differs.**

| model | rho @ 2 m | rho @ 4 m | change | RMSE 2 m | RMSE 4 m |
|---|---|---|---|---|---|
| **colour ridge (7 features)** | **+0.405** | **+0.417** | +0.012 | 0.1625 | 0.1590 |
| DINOv2 | +0.136 | **+0.310** | **+0.174** | 0.1572 | 0.1594 |
| ResNet18 (random init) | −0.049 | +0.215 | +0.264 | 0.1747 | 0.1536 |
| DINOv3 | −0.014 | +0.008 | +0.022 | 0.1659 | 0.1694 |

**Context genuinely helps DINOv2**: +0.174 in rank correlation on identical data.
This is the first positive effect found in this line of work.

**Without the control the effect looks roughly 40 % larger than it is.** Measured
against the full 167-sample set, DINOv2 appears to go from −0.041 to +0.310. On
the matched subset it was already +0.136 at 2 m: the stricter clearance selects
easier samples, and that selection accounts for a substantial part of the
apparent gain. Any future context result must be reported against a matched
control.

**The colour ridge still wins.** +0.417 against DINOv2's +0.310. Even with
context, no deep model beats a seven-feature linear model on mean RGB,
greenness, brightness, colour spread and greyscale std. **The bar is
rho = +0.417.**

Seed stability, 3 seeds: DINOv2 tightened with context (+/-0.120 -> +/-0.042)
while ResNet18 loosened (+/-0.105 -> +/-0.159), consistent with the earlier
finding that frozen DINO features are far more seed-stable than a scratch CNN.

## Context is capped by altitude, not by the method

Clearance must grow with the image, and sample count collapses:

| context | required clearance | samples |
|---|---|---|
| 2 m | 3.5 m | **167** |
| 4 m | 4.9 m | 94 |
| 6 m | 6.3 m | 57 |
| 8 m | 7.8 m | **0** |

At 6 m every model degrades (ridge +0.088, DINOv2 −0.185) but with test n=19 that
is mostly noise, not evidence against context.

8 m is *geometrically impossible at 10 m AGL*. The nadir footprint is 11.55 m
across (+/-5.77 m); an 8 m patch has a 5.66 m half-diagonal, so its centre must
sit within 0.11 m of nadir — and the selected frames put it 3.4–4.2 m out.

**The fix is altitude, not tuning.** At ~20 m AGL the footprint is +/-11.5 m and
8 m of context fits with room to spare. Since the tiles carry no texture at any
altitude (see `results/20260921_aerial_imagery_has_no_signal`), flying higher
costs nothing that was being used — it trades resolution we cannot exploit for
context we can.

## Recommended next capture

20 m AGL, longer UAV lead, Husky positioned by the user. Pre-registered question:
**does DINOv2 at 8 m context beat rho = +0.417?** If it does not, the conclusion
is that in this environment terrain awareness is carried by colour/class and
frozen deep features add nothing a linear model does not already capture.

## Reproduce

```
python3 -m ml.aerial_features.pipeline <config with image_context_m> <out>
python3 scripts/colour_ridge_baseline.py <out>/dataset.json ridge.json --metric Mz
python3 -m ml.dinov2.regressor train <out>/dataset.json tr --metric Mz \
    --epochs 40 --seed 0 --device cuda
```

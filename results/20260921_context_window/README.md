# 20260921_context_window — wider image context around the labelled patch (RETRACTED)

**Date:** 2026-09-21 · **Status: RETRACTED.** Every Spearman number here was measured on one held-out split.
Under leave-one-run-out over all 9 runs the colour ridge scores pooled ρ = +0.012, not +0.405/+0.417, and no
model's 95 % interval excludes zero (banner at the top of [RESULTS.md](RESULTS.md); `../20260921_SYNTHESIS.md`).
What survives: the matched-control design and the sample-count arithmetic below.

## What was run

`ml/aerial_features/pipeline.py` gained `image_context_m`: the image may cover more ground than the labelled
patch (same centre); the label still uses the 2 m `patch_size_m`. Datasets with 2, 4, 6 and 8 m of context
were built from the 167-sample corrected dataset (`../20260921_dataset_rebuild_corrected/`). Because wider
images need a larger robot clearance, 2 m vs 4 m was compared on the identical 94 surviving samples (matched
control). ResNet18 (random init), DINOv2, DINOv3 and the colour ridge, 3 seeds, CUDA.

## Numbers as written (single split — retracted)

| Model | ρ @ 2 m | ρ @ 4 m | RMSE 2 m | RMSE 4 m |
|---|---|---|---|---|
| colour ridge (7 features) | +0.405 | +0.417 | 0.1625 | 0.1590 |
| DINOv2 | +0.136 | +0.310 | 0.1572 | 0.1594 |
| ResNet18 (random init) | −0.049 | +0.215 | 0.1747 | 0.1536 |
| DINOv3 | −0.014 | +0.008 | 0.1659 | 0.1694 |

Still valid (geometry, not statistics): required clearance and surviving samples — 2 m: 3.5 m, 167; 4 m:
4.9 m, 94; 6 m: 6.3 m, 57; 8 m: 7.8 m, 0. An 8 m context does not fit the ±5.77 m footprint at 10 m AGL.

## Contents

| File | What it is |
|---|---|
| `RESULTS.md` | write-up with the RETRACTED banner |
| `context_2m_4m_6m.png` | the same locations at 2, 4 and 6 m of context |

The context datasets and trained models themselves are not in this folder (location not recorded; unverified).
All files here are tracked in git.

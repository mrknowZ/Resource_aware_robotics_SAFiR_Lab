# 20260921_feature_probe — linear probes on frozen DINOv2 / DINOv3 features

**Date:** 2026-09-21 · **Status: exploratory; carries an interpretation correction** (banner at the top of
[RESULTS.md](RESULTS.md), pointing to `docs/status/ISSUE_RESOLUTION_20260921.md`): absence of significance is
not proof of no skill, nonlinear encoders *can* create linear separability, and probe scores do not prove a
causal explanation involving DINO pretraining. The numbers are unchanged. The Mz probe is a null result.

## What was run

On `../20260921_dataset_rebuild_corrected/` (167 samples, 9 runs): frozen DINOv2 ViT-S/14 and DINOv3 ViT-S/16
features (CLS token, mean patch token, both concatenated) were extracted once, plus two controls (7 colour
features, 8×8×3 raw pixels). Ridge probes were scored by leave-one-run-out with pooled out-of-fold Spearman
(Mz) and pooled accuracy/AUC (vegetation class by greenness). Ridge and Spearman come unmodified from
`scripts/colour_ridge_baseline.py`.

## Headline numbers (copied from RESULTS.md)

Mz, pooled ρ: dino2_cls +0.011, dino2_mean +0.077, dino3_cls +0.013, dino3_mean +0.184, dino3_concat +0.234,
colour7 +0.015, raw_pixels192 −0.000 — every feature set sits inside a fold-to-fold spread of ~0.3.

Vegetation class, pooled AUC: dino3_mean 0.644 (best DINO), dino2_cls 0.639, **raw 8×8 pixels 0.872**, **colour7
0.946**. The write-up's reading ("frozen DINO is worse than raw pixels at separating vegetation from pavement")
is qualified by the correction above.

The single-split colour-ridge value was reproduced here as ρ = +0.309 on the dataset's fixed split, and shown to
collapse to +0.015 under leave-one-run-out.

## Contents

| Item | What it is |
|---|---|
| `RESULTS.md` | write-up |
| `extract_features.py`, `probe.py`, `collapse_check.py` | the scripts that produced this folder (run from here; interpreter not recorded, unverified) |
| `features/` | cached arrays: `dino2_cls.npy`, `dino2_mean.npy`, `dino3_cls.npy`, `dino3_mean.npy`, `colour7.npy`, `raw_pixels192.npy`, `greenness.npy`, `Mz.npy`, `Momega.npy`, `patch_id.npy`, `run_id.npy`, `split.npy`, `meta.json` |
| `regression_results.json`, `classification_results.json`, `collapse_results.json` | numeric outputs |

All files tracked in git.

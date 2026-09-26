# 20260921_imagery_ceiling — how much the aerial imagery can say about Mz

**Date:** 2026-09-21 · **Status: exploratory, null.** Offline analysis only (no simulator). Under
leave-one-run-out, no feature set's pooled Spearman is distinguishable from zero. The write-up states that the
test is underpowered (9 runs) and cannot rule out a true ρ of ~0.15–0.2. Full write-up:
[RESULTS.md](RESULTS.md). Later caution on reading this as "no signal": `docs/status/ISSUE_RESOLUTION_20260921.md`.

## What was run

On `../20260921_dataset_rebuild_corrected/` (167 samples, 9 runs), with the ridge and Spearman formulas of
`scripts/colour_ridge_baseline.py`:

1. **Resolution ablation** — patches box-filtered from 64×64 down to 1×1, 7 colour features recomputed.
2. **Colour spaces and texture families** — HSV, Lab, gradient, LBP, FFT band energies.
3. **Bigger crops** from the source frames.
4. A cross-check of the fixed-split number against the rotation protocol.

## Headline numbers (copied from RESULTS.md)

| Input | Pooled ρ (n = 167) |
|---|---|
| 64×64 | +0.012 |
| 16×16 | +0.015 |
| 8×8 | +0.009 |
| 2×2 | +0.061 |
| 1×1 (mean colour only) | +0.033 |

Bottom line as written: ceiling ≈ 0.01–0.12 depending on feature set, fold-to-fold spread 0.25–0.4; 1×1 mean
colour matches the full patch; no colour space or texture family beats the 7-colour baseline by more than
noise; 8 m crops survive on only 12/167 samples, so larger context cannot be judged from this data.

## Contents

| Item | What it is |
|---|---|
| `RESULTS.md` | write-up |
| `scripts/` | `lib.py`, `features.py`, `part1_resolution.py`, `part2_colorspace_texture.py`, `part3_bigger_crops.py`, `fixed_split_check.py` (the four `part*`/`fixed_split_check` scripts hard-code absolute paths under `/home/holetown/resource_aware_exploration`) |
| `data/` | `part1_resolution.json`, `part2_colorspace_texture.json`, `part3_bigger_crops.json`, `fixed_split_check.json` |

All files tracked in git.

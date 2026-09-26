# 20260921_aerial_imagery_has_no_signal — Cesium patches carry almost no texture

**Date:** 2026-09-21 · **Status: diagnostic finding (measurement stands; inference qualified).** The texture
measurement is solid. Its inference that blur is *why* the models failed was later confounded by the 3 m
misregistration found the same day (`../20260921_homography_alignment_check/RESULTS.md`, "What this changes"),
and the write-up's own "Revision after peer critique" lists clock mapping and body-height variation as open.
Write-ups: [RESULTS.md](RESULTS.md) (offline analysis) and [SOLUTION_ATTEMPT.md](SOLUTION_ATTEMPT.md) (live test).

## What was run

- `RESULTS.md` — offline: training-fit vs test performance of the WP5 models, Laplacian variance and contrast
  of all 167 patches, and a measured in-frame control (vegetation vs pavement).
- `SOLUTION_ATTEMPT.md` — live against the running simulator (`/Game/CityMapCalibrated`, UAV over a stationary
  Husky): altitude sweep 10 → 2.5 m, reasoning about Cesium `maximumScreenSpaceError`, and a power spectrum of the
  tile texture.

## Headline numbers (copied from the write-ups)

- Laplacian variance over 167 patches: median 1.9 × 10⁻⁵ (p10 9.4 × 10⁻⁶, p90 2.7 × 10⁻⁴, max 1.6 × 10⁻³);
  median RGB contrast 0.042.
- Train vs test: ResNet18 explains ~87 % of training variance yet tests at Spearman −0.052 (DINOv2 ~55 % /
  +0.174, DINOv3 ~42 % / −0.085).
- Altitude sweep: a 4× lower altitude (10 → 2.5 m) buys only **1.27×** more detail.
- Tile texture: 99 % of image power lies at wavelengths longer than **0.38 m**, although the image is sampled at
  2.25 mm/px.
- Control: the Husky mesh (1.03 × 10⁻²) resolves **2196×** sharper than the pavement beside it — the camera path
  is fine; the Cesium ground tiles are the limit.

This finding superseded the "collect ~19 minutes of clean driving" recommendation of
`../20260921_capture_yield_diagnosis/`.

## Contents

| File | What it is |
|---|---|
| `RESULTS.md` | offline analysis, with the revision after peer critique |
| `SOLUTION_ATTEMPT.md` | live test of three remedies (all fail) |
| `altitude_sweep.json` | altitude-sweep measurements |

All files tracked in git.

# 20260921_patch3m — 3 m patch variant of the corrected dataset (no evaluation recorded)

**Date:** 2026-09-21 (first committed in `5cbf72f`, 2026-09-22, described there only as "a 3 m patch
dataset"). **Status: dataset only; no evaluation of it is recorded in `results/` (unverified whether one was
run).** Exploratory, with the same unverified clock/geometry assumptions as `../20260921_dataset_rebuild_corrected/`.

## What was built (from `build_config.json` and `dataset/dataset.json`)

The same 9 autonomous-avoid captures as the corrected 2 m dataset, with 3 m patches: spacing 1.5 m, 64 px,
label band 1–30 Hz, speed variation ≤ 20 %, robot clearance 4.22 m, image lead 2–12 s.
`dataset.json`: `status: generated`, `domain: synthetic`, **91 samples**, splits train 56 / val 13 / test 22.
Adaptations recorded: site holdout; single aerial view preceding the label with the robot clear of the patch;
planar precomputed homography.

## Contents

| Item | What it is |
|---|---|
| `build_config.json` | build settings and the 9 runs |
| `dataset/dataset.json`, `dataset/patches/` | 91 samples and patch PNGs |

All files tracked in git.

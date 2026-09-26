# 20260921_dataset_rebuild_corrected — the 167-sample dataset rebuilt with corrected geometry

**Date:** 2026-09-21 · **Status: exploratory dataset.** Rebuilt with the per-vehicle frame fix and the
earlier-frame view selection (0 of 167 patches contain the robot, per `../20260921_SYNTHESIS.md`). Every model
result computed on it is null (pooled ρ indistinguishable from zero), and the rankings first reported on it were
retracted. Remaining unverified assumptions: cross-stream clock mapping and the flat-ground homography
(`docs/status/ISSUE_RESOLUTION_20260921.md`). There is no write-up in this folder; facts below are read from
its files.

## What was built

The same 9 autonomous-avoid captures (their metadata says `/Game/CityMap`, the WP5 write-ups say `/Game/CityMapCalibrated`; see `experiments/README.md`, map note), re-imported with corrected geometry:
`20260920_195541`, `201216`, `202904`, `203501`, `204311`, `205044`, `205724`, `210552`, `20260921_024528`
(`build_config.json`). Settings: 2 m patches, 1 m spacing, 64 px, label band **1–30 Hz**, speed variation
≤ 20 %, robot clearance 3.5 m, image lead 2–12 s.

`dataset/dataset.json`: `status: generated`, `domain: synthetic`, **167 samples**, splits train 112 / val 18 /
test 37.

Note: the 1–30 Hz band was set before the 2026-09-24 finding that the simulated Husky IMU has only ~40–55
genuine updates per second (`docs/knowledge_base/data_pipeline.md`); whether that limit applies to these
earlier `/Game/CityMap` captures was not checked (unverified).

## Used by

`../20260921_context_window/` (2 m set), `../20260921_feature_probe/`, `../20260921_imagery_ceiling/`,
`../20260921_label_analysis/`, and the leave-one-run-out table in `../20260921_SYNTHESIS.md`.

## Contents

| Item | What it is |
|---|---|
| `build_config.json` | build settings and the 9 runs |
| `dataset/dataset.json`, `dataset/patches/` | samples and 167 patch PNGs |

All files tracked in git (small PNGs).

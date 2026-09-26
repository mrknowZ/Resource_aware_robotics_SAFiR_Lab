# 20260924_round2_dataset_by_area — round-2 dataset relabelled by area

**Date:** 2026-09-24 · **Status: input of the null result in `../20260924_round2_eval_by_area/`.** Same 120
samples as `../20260924_round2_dataset/`; only the grouping differs.

## What it is

`scripts/make_area_holdout_dataset.py` copied the round-2 dataset and replaced each sample's `run_id` and
`site_id` with its area, so that `scripts/loro_cv.py` holds out a whole area instead of one run. Runs in the
same area share terrain, so holding out a single run can leak its ground into training through a neighbour;
holding out an area is the stricter test. The source dataset is not modified; patches are copied (the trainers
reject symlinks).

Mapping (`area_map.json`): YD2/YD3/YD4 → `yard`, NO2/NO4 → `north`, SE1/SE2 → `se`, SW2/SW5 → `sw`.
Samples per area (from `dataset.json`): yard 40, north 33, se 28, sw 19 (total 120). Four areas means only four
folds, so the test is coarse (write-up).

## Contents

| Item | What it is | In git |
|---|---|---|
| `dataset.json` | the relabelled samples (sha256 `0b01e4d7…`, matches `../20260924_round2_eval_by_area/protocol.json`) | yes |
| `area_map.json` | run → area mapping | yes |
| `patches/` | 120 copied patch PNGs | no (git-ignored) |

Command (from the script's docstring):
`python3 scripts/make_area_holdout_dataset.py results/20260924_round2_dataset/dataset results/20260924_round2_dataset_by_area --map area_map.json`
(the exact invocation used is not recorded; unverified).

# 20260924_round2_dataset_attempt1_nogapfix — superseded first build of the round-2 dataset

**Date:** 2026-09-24 · **Status: superseded. Not used by any evaluation. Do not use.** Replaced by
`../20260924_round2_dataset/`.

## What it is (from its own files)

- `imports.json` lists 10 runs: 8 imported (YD2, YD3, YD4, NO2, SE2, SE1, SW2, SW5), 2 failed:
  - **NO4**: `logs/NO4_import.log` ends in `no *.png frames found` — no image had drone poses close enough in
    time. The name ("no gap fix") and the round-2 write-up's fix table ("1 Hz images → drone-pose brackets
    1.21–1.25 s → bracket limit 1.3 s") point to the drone-pose bracket limit; that option is not recorded in
    `build_config.json`, which is identical to the final build's (unverified).
  - **SW4**: `logs/SW4_import.log` ends in `invalid drone height above ground plane: -0.38` — the drone was on
    the ground. SW4 was later excluded from round 2 (probable drone–Husky collision).
- `acceptance.json`: 99 samples (YD2 18, YD3 12, YD4 10, NO2 18, SE2 8, SE1 14, SW2 10, SW5 9),
  `accepted: false`.
- Manifest paths inside point to `results/20260924_round2_dataset/`: the build ran under the final name and was
  renamed afterwards.

## Contents

`build_config.json`, `acceptance.json`, `imports.json`, `imports/`, `staging/`, `logs/`, `dataset/` — layout
in `../README.md`. Git-ignored (`results/*_attempt*/`); local only.

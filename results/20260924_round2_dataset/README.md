# 20260924_round2_dataset — Cesium round-2 dataset (120 samples, 9 runs, 5 surfaces)

**Date:** 2026-09-24 · **Status: used for the null results in `../20260924_round2_eval_by_run/` and
`../20260924_round2_eval_by_area/`.** `acceptance.json` says `accepted: false` because two runs have fewer
than 10 samples (SE2 9, SW5 9); the round-2 write-up reports this ("7 of 9 runs meet the ≥ 10 bar").
Simulated data (`domain: synthetic`, HERCULES CPHusky, `/Game/CityMapCalibrated`, Cesium tiles).

## What was built

`scripts/build_route_dataset.py` over 9 route captures of the `20260924_round2*` sessions:

| Run | Terrain (`build_config.json`) | Area (`area_map.json`) | Samples (`acceptance.json`) |
|---|---|---|---|
| YD2, YD3, YD4 | gravel_yard | yard | 18, 12, 10 |
| NO2 | paved_lot | north | 18 |
| NO4 | grass_strip | north | 15 |
| SE1, SE2 | grass_field | se | 19, 9 |
| SW2, SW5 | paved_road | sw | 10, 9 |

Settings are the same as round 1 (`build_config.json`): 5 m patches, 1 m spacing, 64 px, label band 1–15 Hz,
speed variation ≤ 20 %, robot clearance 5.0 m; drone-pose bracket 1.3 s (importer option, from
`../20260924_round2_eval_by_run/RESULTS.md`).

## Headline numbers (from `acceptance.json`)

120 samples; Mz mean 0.0524, std 0.130, min 0.0000522, max 0.777; Spearman(Mz, speed) +0.013. All 120
patches robot-free (automatic scan + `patch_contact_sheet_all.png`, per the write-up).

**Excluded routes** (write-up): NO1 (Husky fell through the world), SW1 (placement refused), SW4 (drone
started on the ground; probable collision with the Husky, labels contaminated).

## Contents

| Item | What it is | In git |
|---|---|---|
| `build_config.json`, `acceptance.json`, `imports.json`, `area_map.json` | settings, checks, per-run import record, run → area | yes |
| `patch_contact_sheet_all.png` | all 120 patches | yes |
| `imports/<run>/`, `staging/<run>/`, `logs/` | importer output, staged streams, logs | no |
| `dataset/` | `dataset.json` (sha256 `573a9631…`, matches the by-run protocol) + `patches/` | no |

Superseded build: `../20260924_round2_dataset_attempt1_nogapfix/`. Area-relabelled copy:
`../20260924_round2_dataset_by_area/`. Plan: `docs/plans/TESTING_PLAN_ROUND2.md`.

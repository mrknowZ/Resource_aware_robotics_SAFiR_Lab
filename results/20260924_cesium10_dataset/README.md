# 20260924_cesium10_dataset — Cesium round-1 dataset (57 samples, not accepted)

**Date:** 2026-09-24 · **Status: used for the null result in `../20260924_cesium10_eval/`. The dataset fails
its own acceptance check** (`acceptance.json`: `accepted: false`, because `at_least_10_per_run` is false).
Simulated data (`domain: synthetic`, HERCULES CPHusky).

## What was built

Built with `scripts/build_route_dataset.py` from 10 route captures (runs R01, R03, R04, R05, R07, R08, R09,
R11, R14, R17) of the `20260924_cesium10*` sessions. Settings (`build_config.json`): 5 m patches, 1 m spacing,
64 px images, label band **1–15 Hz** (the paper uses 1–30 Hz; the simulated IMU has only ~34–44 genuine
updates/s), speed 0.3–1.5 m/s, speed variation ≤ 20 %, robot clearance 5.0 m. The IMU was rebuilt from genuine
updates at 100 Hz (`imports.json` → `imu_derivation`).

## Headline numbers (from `acceptance.json`)

- 57 samples: R01 8, R03 8, R17 8, R07 7, R04 6, R14 5, R05 4, R08 4, R11 4, R09 3.
- Mz mean 0.00436, std 0.00709, min 0.0000723, max 0.0466.
- Spearman(Mz, speed) −0.176 → `mz_not_speed_driven: true`; `label_variance_nonzero: true`.
- All 57 patches were checked for the robot (automatic scan + `patch_contact_sheet_all.png`): none contains it
  (`../20260924_cesium10_eval/RESULTS.md`).

## Contents

| Item | What it is | In git |
|---|---|---|
| `build_config.json` | build settings and the run list (terrain per run, manifest path) | yes |
| `acceptance.json` | counts, label statistics, checks | yes |
| `imports.json` | per run: capture path, status, IMU derivation | yes |
| `patch_contact_sheet_all.png` | all patches on one sheet | yes |
| `imports/<run>/` | importer output: `imu.csv`, `poses.csv`, `run_manifest.json`, settings/clock snapshots, `images_skipped.json` | no |
| `staging/<run>/` | rebased copies of the capture streams | no |
| `logs/` | preflight and import logs per run, `pipeline.log` | no |
| `dataset/` | `dataset.json` (sha256 `e5119347…`, matches `../20260924_cesium10_eval/protocol.json`) and `patches/` | no |

Superseded builds, kept: `../20260924_cesium10_dataset_attempt1_dronegap0.8/` and
`../20260924_cesium10_dataset_attempt2_INVALID_clearance3.5/`.

This dataset sits in `results/` by mistake and stays there: the manifests hold absolute paths
(`docs/knowledge_base/README.md`).

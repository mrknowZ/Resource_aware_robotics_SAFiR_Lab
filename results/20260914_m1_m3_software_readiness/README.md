# 20260914_m1_m3_software_readiness — software readiness check on FIXTURE data

**Date:** 2026-09-14 · **Status: software test only. Every number in this folder comes from synthetic fixture
data and is not a research result.** Metrics files say `domain: fixture`, `classification: fixture_only`; the
experiment record says `classification: software_preparation_only` and `robot_simulator: none executed;
historical bags read-only`. No folder-level write-up exists here; the record is
`experiments/20260914_m1_m3_software_readiness/` (`commands.txt`, `manifest.json`, `environment.json`,
`tests.txt`).

## What was run (from `experiments/20260914_m1_m3_software_readiness/commands.txt`)

1. `python3 -m ml.data_readiness.audit rosbags --output …/bag_inventory.json` — read-only inventory of the ROS
   bags in `rosbags/`.
2. `.venv-terrain/bin/python -m ml.aerial_features.fixture …/fixture_input` — generate the labelled fixture
   input.
3. `.venv-terrain/bin/python -m ml.aerial_features.pipeline …/fixture_input/config.json …/fixture_dataset` —
   build a fixture dataset.
4. `ml.traversability.baseline train` / `evaluate` with `--allow-fixture`, 1 epoch, for `Mz` and `Momega`.
5. `pytest` over `ml/data_readiness`, `ml/aerial_features`, `ml/traversability`, `ml/terrain_costs`.

The only purpose is to show the code runs end to end. Example (not a result): `fixture_Mz_eval/metrics.json`
reports n = 6, ResNet18 RMSE 0.2202 vs constant 0.2200 — on fixture data, as expected, nothing is learned.

## Contents

| Item | What it is | In git |
|---|---|---|
| `bag_inventory.json` | inventory of `rosbags/` (topics, counts, timing) | yes |
| `artifact_inventory.json` | inventory of repository data/config/evidence files, each classified (e.g. `historical_or_configuration_not_verified_paired_data`) | yes |
| `fixture_input/` | generated fixture images/poses/IMU, `config.json`, `train/ val/ test/` | yes |
| `fixture_dataset/` | fixture `dataset.json` + patches | yes |
| `fixture_Mz_train/`, `fixture_Momega_train/` | `config.json`, `training.json`, `validation.svg`, `best.pt` | yes except `best.pt` |
| `fixture_Mz_eval/`, `fixture_Momega_eval/` | `metrics.json`, `predictions.json` | yes |
| `fixture_patches.png` | contact sheet of fixture patches | yes |

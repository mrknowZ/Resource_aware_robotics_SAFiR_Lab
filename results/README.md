# results/ — evaluations, analyses and (by mistake) datasets

Every evaluation, analysis and write-up of this project, one folder per run, named `YYYYMMDD_<name>/`.
Each folder has a `README.md` (what was run, headline numbers, validity) and usually a `RESULTS.md` or
`BOOTSTRAP.md` (the original write-up). [INDEX.md](INDEX.md) lists all folders with their status keywords;
regenerate it with `python3 scripts/index_records.py`.

## Read this first: the state of the results

- **Every model comparison here is a null result or has been retracted.** No model (ResNet18, DINOv2,
  DINOv3, colour ridge) has shown terrain awareness on any simulator dataset (one WP5 RMSE win over the
  constant predictor was a calibration artefact — see `20260921_wp5_expanded_dataset/`). On the
  2026-09-24 Cesium rounds, DINOv2 and DINOv3 are significantly *worse* than the constant on MAE.
- The 2026-09-24 diagnosis: in the Cesium simulator the vibration label is set by bumps in the collision mesh
  that the aerial image cannot show; even the true surface type does not beat the constant
  (`20260924_round2_eval_by_run/RESULTS.md`, `docs/status/PROJECT_STATUS_2026-09-24.md`).
- All 2026-09-20/21 numbers are **exploratory**: their datasets were built before or around the per-vehicle
  frame fix (patches misregistered by ~3 m before it), their cross-stream clocks were not verified, and every
  model ranking from that day was retracted (`20260921_SYNTHESIS.md`,
  `docs/status/ISSUE_RESOLUTION_20260921.md`).
- The data is **simulated** (HERCULES = Unreal Engine + Cosys-AirSim). Only
  `20260914_field_desktop_validation/` reads a real Jackal recording, and it is a stationary bag.
- Folders with `INVALID` in the name are invalid and kept as evidence; `*_attempt*` folders are superseded
  dataset builds.

## Folders by phase

| Phase | Folders | Status |
|---|---|---|
| ROS 2 / Gazebo and field tooling (Aug–Sep 14) | `20260831T182123Z_j100_warehouse_p1b_r01`, `20260914_field_desktop_validation`, `20260914_m1_m3_software_readiness` | safety abort; real-bag integrity check; fixture-only software test |
| First comparisons, `/Game/CityMap(Calibrated)` Cesium map (Sep 20–21) | `20260920_wp5_three_way_comparison`, `20260921_wp5_expanded_dataset` | null / calibration artefact; misregistered patches |
| Diagnosis of the 2026-09-21 null (Sep 21) | `20260921_capture_yield_diagnosis`, `20260921_aerial_imagery_has_no_signal`, `20260921_homography_alignment_check`, `20260921_corrected_geometry_capture`, `20260921_dataset_rebuild_corrected`, `20260921_patch3m`, `20260921_context_window`, `20260921_feature_probe`, `20260921_imagery_ceiling`, `20260921_label_analysis`, `20260921_visual_check`, loose file `20260921_SYNTHESIS.md` | diagnostics; model rankings RETRACTED; registration fix verified |
| Forest map check (Sep 22) | `20260922_forest_env_check`, `forest_verification` | registration and image checks only |
| Cesium round 1 — 10 routes (Sep 24) | `20260924_cesium10_dataset` (+ `_attempt1_dronegap0.8`, `_attempt2_INVALID_clearance3.5`), `20260924_cesium10_eval` (+ `_INVALID_robot_in_patch`) | **null result**, exploratory (3–8 samples per run) |
| Cesium round 2 — 9 routes, 5 surfaces (Sep 24) | `20260924_round2_dataset` (+ `_attempt1_nogapfix`), `20260924_round2_dataset_by_area`, `20260924_round2_eval_by_run`, `20260924_round2_eval_by_area`, `20260924_figures` | **null result**, explained |
| New simulator and environments (Sep 24) | `20260924_ue54_verification`, `20260924_ra03_test`, `20260924_ra01_test` | UE 5.4 verified; Rural Australia single-run tests (no dataset, no model) |

## Layout of the two main folder types

**Dataset folder** (`scripts/build_route_dataset.py`, e.g. `20260924_round2_dataset/`):

| Item | Content | In git |
|---|---|---|
| `build_config.json` | patch size, label band, sampling limits, clearance, and the list of runs (id, terrain, manifest path) | yes |
| `acceptance.json` | sample counts per run, label statistics, acceptance checks, `accepted` | yes |
| `imports.json` | per run: source capture path, import status, IMU derivation (genuine update rate, resampling) | yes (current builds) |
| `area_map.json` | run → area mapping (round 2) | yes |
| `patch_contact_sheet*.png` | every patch on one sheet, checked by eye for the robot | yes |
| `imports/<run>/` | importer output per run: `imu.csv`, `poses.csv`, `run_manifest.json`, settings and clock snapshots, `images_skipped.json` | no |
| `staging/<run>/` | rebased copies of the capture streams used by the importer | no |
| `logs/` | `<run>_preflight.log`, `<run>_import.log`, `pipeline.log` | no |
| `dataset/dataset.json`, `dataset/patches/` | the samples (patch id, run, split, labels `Mz`/`Momega`, provenance hashes) and 64×64 patch PNGs | no |

**Evaluation folder** (`scripts/loro_cv.py`, then `scripts/bootstrap_eval.py`, e.g. `20260924_round2_eval_by_run/`):

| Item | Content | In git |
|---|---|---|
| `protocol.json` | dataset path and sha256, models, seeds, epochs, ResNet weights and sha256, evaluation source hash | yes |
| `loro_summary.json` | per-fold and pooled Spearman, RMSE, MAE for each model and the constant; `status` | yes |
| `bootstrap_summary.json`, `BOOTSTRAP.md` | cluster bootstrap by run: model − constant with 95 % intervals, `learned` flag | yes |
| `RESULTS.md` | the write-up | yes |
| `fold_<i>_<held-out run>/` | one cross-validation fold: `dataset.json` + `patches/` (copied per fold), `<model>_s<seed>_tr/` (checkpoint `best.pt`, `config.json`, `training.json`, `validation.svg`), `<model>_s<seed>_ev/` (`metrics.json`, `predictions.json`), `*_train.log`, `*_evaluate.log`, `ridge.json`, `ridge.log` | no (git-ignored) |

`loro_summary.json` averages metrics over seeds; `bootstrap_summary.json` first averages the seeds' predictions
per sample. The two therefore give slightly different pooled numbers for the same run (for example DINOv2
pooled ρ −0.220 vs −0.252 in `20260924_cesium10_eval`).

Older folders (`20260920_*`, `20260921_wp5_*`, `20260914_m1_m3_*`) use the earlier trainer layout
`<model>_<metric>_train/` and `<model>_<metric>_eval/` (or `_s<seed>_`), with a `comparison.json`.

## Datasets are here, not in datasets/

The 2026-09-21 and 2026-09-24 datasets were built under `results/` by mistake. They stay here: their
manifests hold absolute paths, and moving them would break them (`docs/knowledge_base/README.md`). Future
datasets go to `datasets/` (see [../datasets/README.md](../datasets/README.md)).

## What is in git

Summaries (`RESULTS.md`, `BOOTSTRAP.md`, `*_summary.json`, `protocol.json`, `acceptance.json`, figures) are
tracked. Git-ignored and local only (`.gitignore`): `fold_*/`, dataset payloads (`dataset/`, `imports/`,
`staging/`, `logs/`), `*_INVALID_*/`, `*_attempt*/` and `*_dataset_by_area/patches/`. Model checkpoints
(`*.pt`) are ignored everywhere: the `best.pt` files under `results/` exist only on this machine. (Trained
weights belong in `models/` by the project rule; these per-run checkpoints were left where the trainers
wrote them.)

## Reproduce the current pipeline

```bash
# dataset (see docs/knowledge_base/data_pipeline.md for the options)
python3 scripts/build_route_dataset.py OUT --settings SNAPSHOT --capture DIR:RUN:TERRAIN ...
# leave-one-run-out cross-validation (a fresh workdir is required)
python3 scripts/loro_cv.py DATASET/dataset.json WORKDIR --metric Mz --epochs 40 --seeds 0 1 2 \
    --device cuda --ridge --resnet-weights models/pretrained/resnet18_imagenet1k_v1.pth
# cluster-bootstrap intervals -> WORKDIR/BOOTSTRAP.md
python3 scripts/bootstrap_eval.py WORKDIR
# leave-one-area-out: relabel runs as areas, then run loro_cv.py on the result
python3 scripts/make_area_holdout_dataset.py SRC_DATASET_DIR OUT_DIR --map areas.json
# figures (project venv; system matplotlib is broken against NumPy 2)
.venv-terrain/bin/python scripts/plot_round_results.py results/20260924_figures
```

Interpreters and exact options are documented in each script's `--help`; which interpreter each step
needs is not re-verified here (unverified).

## Related

- [`docs/status/PROJECT_STATUS_2026-09-24.md`](../docs/status/PROJECT_STATUS_2026-09-24.md) — the summary of all results
- [`docs/knowledge_base/evaluation.md`](../docs/knowledge_base/evaluation.md) — statistics pitfalls already met
- [`docs/status/ISSUE_RESOLUTION_20260921.md`](../docs/status/ISSUE_RESOLUTION_20260921.md) — correction of the 2026-09-21 interpretation
- [`docs/CODEBASE_MAP.md`](../docs/CODEBASE_MAP.md) — pipeline entry points
- [`../experiments/README.md`](../experiments/README.md) — the captures these results come from

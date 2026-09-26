# 20260924_cesium10_dataset_attempt1_dronegap0.8 — superseded first build of the round-1 dataset

**Date:** 2026-09-24 · **Status: superseded. Not used by any evaluation. Do not use.** Replaced by
`../20260924_cesium10_dataset/`.

## What it is (from its own files)

- `imports.json`: only 5 of the 10 runs imported (R05, R07, R03, R04, R09). R17, R11, R01, R14 and R08 are
  `import_failed`; their logs end in `no *.png frames found` (e.g. `logs/R17_import.log`), i.e. no image had
  drone poses close enough in time on both sides.
- The name says the drone-pose bracket was 0.8 s. The final round-1 build uses 1.2 s (round 2: 1.3 s)
  because drone poses are
  logged once per image, 0.6–1.25 s apart (`docs/knowledge_base/data_pipeline.md`, "Drone poses sit
  0.6–1.25 s apart"). That option is an importer argument and is not recorded in `build_config.json`, so the
  0.8 s value is taken from the folder name only (unverified).
- `build_config.json` also has `min_robot_clearance_m: 3.5`, the value later found to let the robot into
  5 m patches (see `../20260924_cesium10_dataset_attempt2_INVALID_clearance3.5/`). Whether this build's
  patches contain the robot was not checked (unverified); the folder is not marked INVALID in its name.
- `acceptance.json`: 38 samples (R05 7, R07 9, R03 11, R04 6, R09 5), `accepted: false`.
- The run manifests listed in `build_config.json` point to `results/20260924_cesium10_dataset/imports/...`,
  and the logs to `results/20260924_cesium10_dataset/staging/...`: the build ran under the final folder name
  and was renamed afterwards. Its own `imports/` and `staging/` copies are in this folder.

## Contents

`build_config.json`, `acceptance.json`, `imports.json`, `imports/`, `staging/`, `logs/`, `dataset/`
(`dataset.json` + `patches/`) — same layout as the final dataset (see `../README.md`). Git-ignored
(`results/*_attempt*/`); local only.

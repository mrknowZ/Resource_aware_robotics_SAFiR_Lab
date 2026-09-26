# 20260924_cesium10_dataset_attempt2_INVALID_clearance3.5 — INVALID: robot visible inside patches

**Date:** 2026-09-24 · **Status: INVALID. Do not use.** Replaced by `../20260924_cesium10_dataset/`.

## What happened → why → how found → fix → evidence

- **What:** the second build of the round-1 dataset (all 10 runs imported, 80 samples in `acceptance.json`)
  contained patches with the Husky in them.
- **Why:** the minimum robot clearance was 3.5 m (`build_config.json` → `min_robot_clearance_m: 3.5`), a value
  measured for 2 m patches. With 5 m patches the patch half-width alone is 2.5 m.
- **How found:** the patch contact sheet (`patch_contact_sheet.png` in this folder) showed the robot in 4 of
  24 patches checked (`docs/knowledge_base/WHAT_WHY_HOW_2026-09-24.md`).
- **Fix:** clearance = patch/2 + 2.5 m = 5.0 m for 5 m patches, plus an automatic dark-blob scan and a full
  contact sheet on every build (`docs/knowledge_base/data_pipeline.md`).
- **Evidence it was used and then stopped:** the aborted evaluation
  `../20260924_cesium10_eval_INVALID_robot_in_patch/protocol.json` records this dataset's sha256
  (`e06bf32f…`, matches `dataset/dataset.json` here).

## Contents

`build_config.json`, `acceptance.json` (80 samples, `accepted: false`), `imports.json`, `imports/`,
`staging/`, `logs/`, `dataset/`, `patch_contact_sheet.png`. Manifest paths inside point to
`results/20260924_cesium10_dataset/`: the build ran under the final name and was renamed afterwards.
Git-ignored (`results/*_INVALID_*/`); local only.

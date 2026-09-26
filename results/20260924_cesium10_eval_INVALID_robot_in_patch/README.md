# 20260924_cesium10_eval_INVALID_robot_in_patch — INVALID, aborted evaluation

**Date:** 2026-09-24 · **Status: INVALID. Do not use any number in this folder.**

## What happened

A first leave-one-run-out evaluation of the Cesium round-1 data was started on a dataset built with a robot
clearance of 3.5 m. With 5 m patches that clearance lets the Husky appear inside the patch (the contact sheet
showed the robot in 4 of 24 patches), so a model could learn the robot instead of the ground. The run was
stopped and the folder renamed `_INVALID_robot_in_patch`. The valid evaluation is
`../20260924_cesium10_eval/`.

Evidence:

- `protocol.json` records `dataset_sha256` `e06bf32f…`, which is the hash of
  `../20260924_cesium10_dataset_attempt2_INVALID_clearance3.5/dataset/dataset.json` (checked on disk
  2026-09-25). That dataset's `build_config.json` has `min_robot_clearance_m: 3.5`.
- `protocol.json` still says `workdir: results/20260924_cesium10_eval`: the folder was renamed after the run.
- Cause and fix (clearance = patch/2 + 2.5 m = 5.0 m): `docs/knowledge_base/data_pipeline.md`,
  "Robot inside 5 m patches"; `../20260924_cesium10_eval/RESULTS.md`, deviations table.

## Contents

| Item | What it is |
|---|---|
| `protocol.json` | protocol of the aborted run |
| `fold_0_R01/` | the only fold started: `dataset.json`, `patches/`, ResNet18 seeds 0 and 1 trained and evaluated, seed 2 training log only (incomplete), colour ridge |

There is no `loro_summary.json` and no write-up: the run never finished. Git-ignored (`results/*_INVALID_*/`);
local only.

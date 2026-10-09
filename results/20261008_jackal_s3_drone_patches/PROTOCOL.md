# Preregistered protocol — real Jackal + drone patches, session 3 (written 2026-10-08, before any training)

**Data:** REAL. Jackal j100_0751, recording R1 of 2026-10-07. Video: DJI Mini 5 Pro,
`DJI_20261007172955_0016_D.MP4`, SHA-256 `10a4bc49…b460`. The dataset is
`datasets/20261008_jackal_s3_drone/dataset.json`, domain `real`. It is built only by:
- `scripts/field/extract_dji_telemetry.py`
- `scripts/field/track_robot_in_drone_video.py`
- `scripts/field/align_drone_robot_clock.py`
- `scripts/field/build_trajectory_labels.py`
- `scripts/field/cut_drone_patches.py`
- `scripts/field/build_drone_patch_dataset.py`

Nothing is synthetic or hand-edited.

## Fixed before training
- **Targets:** Mz (1–20 Hz, 50 Hz IMU, per 1.5 m traversal window) and Mω, each trained separately.
- **Training protocol:** `scripts/paper_protocol_cv.py`, the same protocol as the simulation Table I
  (`results/20261003_gimbal_experiment/run_training.sh`):
  - 100 epochs; the best-validation checkpoint is kept;
  - seeds 0, 1, 2;
  - batch 256, learning rate 5e-5;
  - ResNet18 with ImageNet weights (`models/pretrained/resnet18_imagenet1k_v1.pth`) and frozen DINOv2/DINOv3 heads;
  - `--views-field views` (a random view per training step; the canonical view at test time).
- **Folds:** spatial blocks of 15 m in the odometry frame (`run_id` = `site_id` = block).
  - Blocks are assigned to 5 folds by a greedy balance on sample count, in block-name order. Labels are not looked at.
  - Saved as `folds_blocks5.json` before training.
  - Inside each fold, validation is a grouped 10 % of the training blocks (`--group-field site_id`).
- **Baselines on the same folds:**
  - **constant:** the mean of the training fold;
  - **surface oracle:** the training-fold mean of the sample's annotated surface. It falls back to the constant for
    `transition` or an unseen surface. The surfaces are eyeballed by Claude in `surfaces_r1.json` and are not
    operator-confirmed.
- **Uncertainty:** 95 % cluster-bootstrap intervals, resampling blocks (`scripts/bootstrap_eval.py`, 5000 resamples).

## Decision rules (gates)
- **G1 learned something:** the model's RMSE minus the constant's RMSE is < 0, with the whole interval below 0.
- **G2 more than surface type:** the model's RMSE minus the oracle's RMSE is < 0, with the whole interval below 0.
  - If G1 holds but G2 fails, the model is reported as "recognises the surface, nothing finer". That was the
    simulation finding (`results/20261003_blur_investigation/`).
- **Model comparison:** DINOv2 vs ResNet18 and DINOv3 vs ResNet18 use paired bootstrap differences. A model counts as
  better only if the interval excludes 0.
- **Sanity checks before reading any result:**
  - label standard deviation > 0;
  - every patch is predicted exactly once;
  - no source frame or block crosses a split (`validate_splits`);
  - a robot-in-patch contact sheet has been inspected.

## Known limits (stated now, not after the fact)
- One day, one site area and one speed (≈ 0.53 m/s). Only stretches M1 and M2 have video, about 15 min.
- The surfaces are eyeballed. Labels come from wheel-odometry traversal windows, and odometry cannot see slip.
- The drone camera is oblique (−70°) for most frames and straight down for some. Patches are rectified with a
  homography fitted to features on the ground.
- Patches from neighbouring blocks share the same visual appearance of a surface. That is the intended
  generalisation, not a leak: no ground location and no source frame is shared between folds.

## Addendum A — 2026-10-09, written before training on the combined data
- **Data:** `datasets/20261009_jackal_s3_drone_r1r2/` contains 982 REAL patches in 36 blocks.
  - 752 come from R1 (video 0016) and 230 from R2 (video 0022).
  - R2 is a separate grass field, ≥ 18.9 m from any R1 patch by GPS.
  - People screen v2 (`person_screen_v2.json`): a full-frame person box or a patch-level score. It is conservative
    and also drops clean views.
- **Surfaces** (`surfaces_s3.json`): R1 was confirmed by the operator on 2026-10-09. R2 is grass (Claude's
  annotation; all 10-s tiles are grass).
- **Primary test:** the same protocol and gates as above, with 5 block folds (`folds_r1r2_blocks5.json`, balanced on
  sample count only).
- **Secondary test (new site):** train on R1 and test on all of R2 (`folds_r1_to_r2.json`, field `stretch`).
  - G1: the model beats the constant (the R1 training mean).
  - G2: the model beats the surface oracle, which is R1's grass mean.
  - Passing G2 here would mean ranking grass patches on an unseen field, which goes beyond surface type.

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

## Addendum B — 2026-10-09 night, written before training on the VERIFIED dataset (v3)
The user decided there will be no new session; the existing data is to be optimised. Plan:
`docs/plans/S3_VERIFY_OPTIMIZE_DEPLOY_PLAN_2026-10-09.md`. Verification outputs: `results/20261009_s3_verification/`.

**v3 dataset**, built once and frozen before training:
- **Recut with the every-frame robot track (step 1)**, so more patches have an anchor frame. The people screen v2 rule
  is applied to the new views.
- **Excluded patches**, each with a reason in `exclude_patches_v3.json`:
  - (i) readings where the robot stopped, accelerated sharply (> 1 m/s²), or had the joystick released or reversed
    during the window (`readings_*.csv`: flag_stop / flag_accel / flag_cmd), because then the reading reflects
    driving, not ground;
  - (ii) patches whose anchor frame, or any checked frame inside the label window, fails the per-frame robot check
    (`track_check_*`: position > 0.15 m, heading > 10°, or a fit residual > 0.10 m).
- **Surfaces:** patches the visual review found at a boundary are set to `transition` (`visual_review.json`).
  Nothing is relabelled to another surface.
- **Canonical image:** the sharpest kept view. Views below 0.4 × the median sharpness of their surface are dropped.
- **Spatial blocks:** 20 m (chosen from patch retention and block count only; labels not read). Folds are 5,
  balanced by sample count (`folds_v3_blocks5.json`).

**Training and gates:** unchanged (paper protocol, 3 seeds, G1 vs constant, G2 vs surface oracle, block bootstrap),
plus the R1 → R2 new-field test.

**Exploratory variants** (reported as exploratory; the primary decision rests on v3 only):
- (b) labels over a fixed 2 s window centred on the patch;
- (c) 3 m context patches.

**Model for deployment:** the backbone with the lowest pooled v3 RMSE among those passing G1, averaged over Mz and
Mω ranks. If none passes G2, the deployment cost map is documented as surface-level, not a learned advantage.

### Amendment B1 — 2026-10-10, before any v3 training
The every-frame (step-1) recut was worse on the independent quality checks: R2 had 327 accepted patches vs 359 with
the step-4 track (fit_rms 15 vs 8, no_valid_view 92 vs 68). Chaining 4× more frame-to-frame homographies over the ±3 s
anchor fit accumulates error. v3 therefore uses the verified step-4 cuts (`views_0016.json` / `views_0022.json` of
`20261009_jackal_s3_drone_r1r2`, people screen v2). The step-1 tracks are still used for the per-frame robot check
(exclusion rule ii). The decision was made from quality-check counts only; no labels or results were looked at.

## Addendum C — 2026-10-10, written before training (paper-remaining plan, Phase 1)
Plan: `docs/plans/PAPER_REMAINING_WORK_PLAN_2026-10-10.md`. Same patches, views, exclusions and blocks as v3. Only the
labels or the selection change.
- **v4** (`datasets/20261010_jackal_s3_drone_v4/`, 952 patches, 28 blocks):
  - labels smoothed with the paper's N(0, 0.5²) along each run (`labels_smooth05/`);
  - targets Mz, Mω and **Mp = E_motor_J** (∫ V_batt · (I_L + I_R) at 50 Hz over the patch window). E_motor_J is
    chosen before training because the battery power is only logged at 1 Hz.
  - Folds: `folds_v4_blocks5.json`.
- **v4s** (`…_v4s/`, 824 patches, 27 blocks): v4 minus turning patches (heading change > 15°), as in the paper's
  straight-only filter. Targets Mz and Mω; folds `folds_v4s_blocks5.json`.
- **Protocol and gates as in Addendum B** (paper protocol, ResNet18 / DINOv2 / DINOv3, 3 seeds, G1 vs constant,
  G2 vs surface oracle, block bootstrap).
- **Known confound, stated before training:** energy depends strongly on slope (session 2). Packed gravel has the
  lowest energy (median 76 J), possibly because that ground is downhill. The Mp results are reported with the
  within-surface Spearman against mean pitch.

## Addendum D — 2026-10-10, written before training: drone vs front camera (paper Table I, Figs. 3 and 4)
- **Front-camera (UGV) BEV patches.** `scripts/field/cut_front_camera_patches.py` uses the D435 colour frames, flat
  ground and IMU roll/pitch per frame (paper §III-B).
  - The mount was **estimated, not measured** (`results/20261010_s3_front_camera/camera_calibration_used.json`):
    height 0.50 m and tilt 3.5° up, from homography decomposition of 62 frame pairs (height IQR 0.45–0.70 m). Error in
    the mount shifts and stretches the far patches; this is a known limitation.
- **Paired datasets** (`datasets/20261010_jackal_s3_pair_{drone,front,front_all}/`): 885 v4 patches that have a front
  view ≤ 5 m (paper rule); identical labels, blocks and folds (`folds_pair_blocks5.json`).
  - front = views ≤ 5 m, canonical = nearest view.
  - front_all = all views 1–10 m.
- **Table I runs:** drone vs front × Mz, Mω, Mp (E_motor_J) × ResNet18 (the paper's model). DINOv2 and DINOv3 are run
  for Mz only (GPU budget). Same protocol.
  - Primary comparison: paired block bootstrap of RMSE(front) − RMSE(drone), all patches and per surface.
  - The paper's headline: 100 × (front − drone) / front.
- **Fig. 3:** front_all, ResNet18, Mz, `--test-all-views`; RMSE per 1 m distance bin.
- **Fig. 4:** drone patches blurred vertically with σ from the real D435 geometry (`blur_table_test/`), d = 0, 2–10 m;
  ResNet18, Mz, 1 seed per d (GPU budget).
- **Expectation stated now:** the front camera should be worse than the drone, as in the paper. If it is not, the
  first suspect is the estimated mount calibration, not the paper.

## Addendum E — 2026-10-10, written before any of these runs (user: "start the work", options A + B + sensitivity)
**A. Terrain geometry from the drone video (photogrammetry), as in the paper's future work (§V).**
- **Reconstruction:** COLMAP SfM (pycolmap 4.2.1, `.venv-photo/`) on downward drone frames of each corridor.
  - Align to odometry with the per-frame odometry→pixel mappings (`build_odom_mosaic.frame_mappings`).
  - Height map at 0.25 m; per patch: slope along the heading, cross-slope, height range, roughness (residual sd).
  - These are computed from drone imagery only, i.e. features known before driving.
- **Gate A (must pass before any training with geometry):** along the driven path, the drone-derived slope along the
  heading must agree with the robot's IMU mean pitch on the same patches: Spearman ρ ≥ 0.5 on R1 and on R2
  separately.
  - If it fails, geometry is reported as not usable and NOT trained on.
  - The IMU pitch is a label, never an input.
- **If gate A passes:** ResNet18 + geometry (image → backbone; geometry features concatenated before the head), and
  a geometry-only ridge. Same folds and gates as Addendum C, on v4 (Mz, Mω, Mp).

**B. Drone + front camera together** (paired 885 patches, folds `folds_pair_blocks5.json`):
- (B1) Ensemble: the mean of the existing out-of-fold drone and front predictions (ResNet18). No new training.
- (B2) Fused input: one image = drone patch | front patch side by side (each view 128 px), ResNet18, same protocol.
  Views are random drone × front pairs.
- Gates G1/G2 as before. The comparison against drone-only and front-only uses a paired block bootstrap.

**C. Camera-mount sensitivity:**
- Front patches re-cut with height {0.45, 0.55} m × tilt {+2.0, +5.0}° up (estimate 0.50 m, 3.5° up).
- ResNet18, Mz, 3 seeds, the same paired patches and folds.
- **Conclusion rule:** if every variant's front − drone RMSE difference has the same sign and lies within the CI of
  the main run, the drone/front conclusion does not depend on the mount estimate.

The GPU driver user-space library was auto-upgraded on 2026-10-10 06:57 (`nvidia-smi` fails until a reboot); CUDA
compute was tested OK. Recorded here in case timings differ.

## Addendum F — 2026-10-10, written before running (next aspects after addendum E)
1. **Fused drone|front, new field:** train on R1, test on all of R2 (`folds_r1_to_r2.json`, field `stretch`). ResNet18,
   3 seeds, Mz / Mω / E_motor_J on `datasets/20261010_jackal_s3_pair_fused/`. Gates as in Addendum A (secondary): G1
   vs the R1 training mean, G2 vs R1's grass mean.
2. **EXPLORATORY (not confirmatory), drone slope.** Gate A was borderline (ρ 0.47–0.48 at 1.5 m, 0.51–0.53 at 3 m),
   so slope is tested only as exploratory, with the 3 m features (slope_along, slope_cross, rough).
   - Out-of-fold ridge on the paired folds: (a) the surface oracle + slope vs the surface oracle alone; (b) the fused
     prediction + slope vs fused alone. Ridge α = 1.0, features standardised on the training fold.
   - Slope outliers: |slope| > 30° is set to missing (filled with the training-fold median). The threshold was chosen
     before looking at labels: the drone's slope sd is 17–20° on R1 against the IMU pitch sd of 2.7°, so values over
     30° are reconstruction failures.
3. **Route-level model (the professor's input/output list).**
   - Route chunks: consecutive 10 m and 20 m stretches of the driven paths of the 885 paired patches, chunked within
     each recording and stretch. Turns are kept.
   - Measured per chunk: time T, motor energy E (sum of the non-overlapping 1.5 m patches), mean Mz.
   - Predicted per chunk from the out-of-fold patch predictions (pair_fused, pair_drone):
     - E = sum of patch predictions;
     - Mz = mean of patch predictions;
     - T = length / mean commanded speed (image-free).
   - Baselines: (i) length × the training mean energy per metre (image-free); (ii) the surface oracle summed along the
     chunk.
   - Error: RMSE per chunk with a block bootstrap, reported for 10 m and 20 m. The Mz chunk test is reported likewise.

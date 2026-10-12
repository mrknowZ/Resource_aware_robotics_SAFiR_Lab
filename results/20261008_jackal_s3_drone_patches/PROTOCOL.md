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

## Addendum G — 2026-10-11, written BEFORE field session 4 (no session-4 data exists): closing tests C1 and C5
Plan: `/home/holetown/.claude/plans/okay-evalauate-my-project-generic-russell.md`. Field protocol:
`docs/plans/FIELD_SESSION4_PROTOCOL_2026-10-14.md`.

### C1 — does drone imagery predict Mz on independent sites?
- **Data:** session-4 Block 2 lanes only (sites A1, A2, G1, G2, R1, R2). Same pipeline as session 3: 1.5 m patches,
  Mz 1–20 Hz, verification exclusions, people screen, sharpest view.
  - Exclusion rules are those of Addendum B, applied before any model is fitted.
- **Folds (fixed now):** F1 = train {A1, G1, R1} / test {A2, G2, R2}; F2 = the reverse. Validation = a grouped 10 %
  of the training passes. Each patch is in exactly one test fold.
- **Predictors:** constant (training mean); surface oracle (training-site mean per surface); ResNet18, DINOv2 and
  DINOv3 with the paper protocol (100 epochs, 3 seeds, views).
- **Statistics:** cluster bootstrap over **passes** (5000), paired.
- **Verdicts (ResNet18 is the primary model; the others are reported):**
  - **Surface-level generalization:** PASS if RMSE(ResNet18) − RMSE(constant) < 0 with the whole CI < 0; FAIL if the
    CI is entirely > 0; otherwise INCONCLUSIVE.
  - **Beyond surface type:** the same rule against the surface oracle; plus the within-surface Spearman on the test
    sites (reported, no threshold).
- **Secondary:** train on all session-3 v3 patches → test on all session-4 patches (cross-day, cross-site). Same
  verdict rules.
- **If a site cannot be recorded:** the fold that loses its test site is dropped and the reduction is reported. Sites
  are never substituted after seeing the data.

### C5 — supervised route comparison P0 (shortest) vs P2 (drone prior)
- **Routes are fixed before the drive** from the session-3 maps (`results/20261010_s3_deployment/r1_*`), after an
  offline safety gate. A route is rejected if it:
  - leaves the drone-mapped corridor;
  - crosses cells without a prediction;
  - comes within 0.5 m of the corridor edge;
  - or has a maximum predicted Mz above the 99th percentile of the measured session-3 Mz.
- The route sheet records the predicted time, energy and mean Mz of each route.
- **Measured per run** (6 runs, P0/P2 alternating): mean Mz along the route, motor energy, time.
- **Verdict on the prediction:** PASS if the measured mean Mz of P2 is below P0 in all 3 consecutive pairs; FAIL if it
  is above P0 in at least 2 of 3; otherwise INCONCLUSIVE. Energy and time are reported the same way, with no
  threshold.
- The prediction errors (predicted vs measured route totals) are reported.

## Addendum H — 2026-10-11, written BEFORE any session-1/2 evaluation: independent-site tests from EXISTING data
The user's decision: try the existing three field days first, and run a new session only if the results are
unsatisfactory. Drone video exists only for session 3, so the independent-site test uses the sensors present in all
three sessions.
- **Test data (never used for training or tuning):**
  - s1 = 26 Sep 2026, asphalt road outside 3IT;
  - s2 = 4 Oct 2026, grass slope.
  Both differ from session 3 in day and in site.
- **Training data:** session 3 only.
- **Labels:** `build_trajectory_labels.py` with the same settings as v4 (1.5 m patches, Mz 1–20 Hz, smoothing
  σ = 0.5, motion stretches included). Exclusions use the Addendum B driving-artefact rule (stop / accel / joystick
  flags from `verify_label_windows.py`).

### C1-front — front camera (D435 BEV patches)
- **Mount:** estimated per session by ground-homography decomposition of straight-drive frame pairs. The method is
  fixed; labels are never used. The s3 estimate (0.50 m, 3.5° up) is kept for s3.
- **Patches:** `cut_front_camera_patches.py` (views 2–5 m ahead).
- **Training:** the s3 paired front dataset (885 patches). Test = s1 ∪ s2.
- **Predictors:** constant (s3 mean); surface oracle (s3 mean of asphalt / grass); ResNet18 (primary), DINOv2,
  DINOv3; paper protocol, 3 seeds, Mz and Mω.
- **Clusters:** 10 m stretches of each test run.
- **Verdicts (on pooled s1 ∪ s2, primary):**
  - PASS if RMSE(ResNet18) − RMSE(constant) has its whole 95 % CI < 0;
  - FAIL if the whole CI > 0;
  - otherwise INCONCLUSIVE.
  - The same rule against the surface oracle answers "beyond surface type".
  - Spearman over pooled s1 ∪ s2 (does it order grass above asphalt?) and within each session are reported.

### C3 — LiDAR geometry → Mz (no RGB)
- **Features:** `lidar_patch_features.py` (look-ahead scans 1.5–8 m before the patch): slope along, slope cross,
  roughness, step, obstacle, z range, plus |slope|.
- **Model:** ridge (α = 1, standardised on training).
- **Primary test:** train s3 → test s1 ∪ s2, with the same verdict rule as against the constant.
- **Secondary:** 5 spatial-block folds within s3 (`folds_v4_blocks5.json` blocks), against the constant and the
  surface oracle.
- Patches with < 30 LiDAR points get no prediction. They are counted and reported, never filled in.

### Amendment H1 — 2026-10-11, before any s1/s2 evaluation (labels and verification only, no model run)
- **Duplicates:** `--all-motion` labels contain every named-pass patch twice (once in its pass, once in the
  enclosing motion stretch; 515/515 and 552/552). Only **motion-stretch** patches are used (s1 912, s2 689), as in
  session 3.
- **Camera mount:** the s1 estimate (0.54 m, 2.5° up, 279 pairs) agrees with s3 (0.51 m, 4.2° up, which reproduces
  0.50 m / 3.5°). The s2 estimate is unreliable: height 0.80 m with IQR 0.42–1.57 m (the IQR is wider than the value;
  grass breaks the flat-ground assumption).
  - Rule fixed now: a session estimate whose height IQR exceeds its median is not used. s2 uses the s3 mount
    (`config/field/camera/j100_0751_d435_mount_ESTIMATED_20261010.json`); a sensitivity run with the raw s2 estimate
    is reported.
- **Video:** s1 colour frames were re-encoded H.264 (`d435_color.mp4`, all frames) and extracted to JPEG; s2/s3 were
  JPEG at recording. This is a compression difference, stated as a limitation.

## Addendum I — prior-map cross-day test (registered 2026-10-11, BEFORE any training on dataset v5)
- **Question:** can a drone map flown once (s3, 7 Oct) predict the robot's response on drives made on other days
  (s1 26 Sep, s2 4 Oct) over the same ground? This is the deployment use case ("fly once, plan later").
  It is a **cross-day, same-site** test, not a new-site test (data audit 2026-10-11).
- **Data:** `datasets/20261011_prior_map_v5` (2068 samples). All images are cut from the s3 drone mosaics
  (2.5 cm/px). s1/s2 poses are LiDAR-registered (≈ ±1 m). Driving artefacts are removed; s3 = the eye-verified v4
  patches.
- **Split:** train s3 (952) → test s1 + s2 (1116); `folds_cross_day.json`.
- **Models (in order, GPU):** DINOv2, DINOv3 (frozen + head), then ResNet18 (fine-tuned); 3 seeds; 100 epochs; paper
  protocol settings.
- **Targets:** Mz (primary), Mω, E_motor_J.
- **Baselines:** constant = s3 mean; surface oracle = s3 mean per surface (asphalt for s1, grass for s2).
- **Statistics:** cluster bootstrap over 10 m stretches (5000).
  - PASS = the 95 % CI of (model − constant) is entirely < 0.
  - Also reported against the oracle.
  - Spearman within each session.
- **Interpretation fixed now:**
  - beating the constant but not the oracle = surface-level transfer only;
  - registration error (±1 m) can only blur within-surface detail, not the surface level.

## Addendum J — clean-label retraining (registered 2026-10-11, BEFORE training)
- **Why:** same-spot readings differ partly because of driving: acceleration, speed change and turning on asphalt
  (`results/20261011_repeatability/RESULTS.md`).
- **Data:** dataset v5 (prior-map patches, all sessions) keeping only STEADY windows: v_cv < 0.10,
  acc_max < 0.5 m/s², yaw rate < 10 °/s, joystick range < 0.05 m/s (readings from `verify_label_windows.py`)
  → `datasets/20261011_prior_map_v6_steady`.
- **Tests:**
  - (J1) within s3: 5 folds grouped by 40 m blocks;
  - (J2) cross-day: train s3 → test s1 + s2.
- **Models:** DINOv2, DINOv3, ResNet18; 3 seeds; 100 epochs; GPU. **Targets:** Mz (primary), Mω.
- **Baselines and statistics:** as in Addendum I (constant, surface oracle; cluster bootstrap over 10 m stretches).
- **Decision fixed now:**
  - if a model beats the surface oracle (whole CI < 0), cleaner labels expose within-surface skill;
  - if not, the surface-level conclusion stands with clean labels too.

## Addendum K — DINO token clusters for within-surface differences (registered 2026-10-12, BEFORE running)
- **Question (user, 2026-10-12):** DINO splits an image into small squares and groups them by appearance (coloured
  clusters). Do these groups explain vibration differences WITHIN one surface, beyond knowing the surface type?
- **Data:** `datasets/20261011_prior_map_v6_steady` (1468 steady patches, drone mosaic, 1.5 m, 2.5 cm/px source).
- **Features:** frozen DINOv2 ViT-S/14 (primary) and DINOv3 ViT-S/16 (secondary) patch tokens at 224 px
  (16 × 16 = 256 tokens of ≈ 9 cm each per patch). L2-normalised; k-means (GPU, cosine, 50 iterations, seed 0) with
  k = 8 (primary) and 16, fitted on the TRAINING fold's tokens only. Per patch: the share of its tokens in each cluster.
- **Predictors (ridge, α = 1, standardised, fitted on the training fold):** A = surface one-hot (≈ surface oracle);
  B = surface one-hot + cluster shares.
- **Tests:** J1 within s3 (5 folds, 40 m blocks); J2 cross-day s3 → s1 + s2. **Targets:** Mz (primary), Mω.
- **Statistics:** cluster bootstrap over 10 m stretches (5000). PASS = 95 % CI of RMSE(B) − RMSE(A) entirely < 0.
  Also the mean within-surface Spearman of B's predictions.
- **Decision fixed now:** PASS on Mz in J1 AND J2 with DINOv2 k = 8 = DINO groups add within-surface skill. Otherwise
  the surface-level conclusion stands; other k / DINOv3 / Mω results are reported as secondary, not as the verdict.
- **Figure:** coloured cluster map of the s3 R1 mosaic (k = 8, fitted on all s3 tokens; unsupervised, figure only).

## Addendum L — whole-frame DINO features (registered 2026-10-12, BEFORE running)
- **Idea (user, 2026-10-12):** run DINOv2 on the WHOLE drone image (each spot seen with its surroundings), label the
  squares the robot drove over, learn "look → cost", then predict every square of a new drone image for planning.
- **Features:** session-3 drone frames (R1 video 0016, R2 video 0022), about one per second, with a verified mapping
  (`build_odom_mosaic.frame_mappings`, robot check flag 0). Each frame is resampled to a north-up odometry grid at
  2.5 cm/px, up to 20 m around the robot, from the 1920 px decoded frame. Frozen DINOv2 ViT-S/14 on the whole grid
  image (one forward pass; tokens ≈ 35 cm). A labelled patch's feature = mean of the tokens inside its 1.5 m square,
  only from frames where the patch centre is 1.9–4.0 m from the robot (robot never inside, mapping accurate), averaged
  over all such frames. JAFAR is NOT used here (planned as a later comparison).
- **Predictors (same ridge, α chosen by inner 5-fold CV on the training fold, grid 10^-1…10^4):**
  A = surface one-hot; B = DINOv2 pooled feature of the dataset's 1.5 m patch crop (the current method);
  C = whole-frame DINOv2 feature (the new method).
- **Data / tests:** `datasets/20261011_prior_map_v6_steady` patches that get a whole-frame feature. J1 within s3
  (5 folds, 40 m blocks); J2 cross-day s3 → s1 + s2 (s1/s2 positions LiDAR-registered into the s3 frames, ±1 m).
  Targets: Mz (primary), Mω. Same samples for A, B, C.
- **Statistics:** cluster bootstrap over 10 m stretches (5000). Primary: C − B (does whole-frame context beat the
  crop?) and C − A (does it beat the surface type?), Mz, J1 and J2. PASS = 95 % CI entirely < 0.
- **Decision fixed now:** C − B PASS in J1 and J2 = whole-frame features are better than crops. C − A PASS = they also
  see within-surface differences. Anything else is reported as it is.
- **Deployment figure (not a test):** head trained on all labelled patches → cost of every square in held-out frames,
  "unknown" where the feature is farther from all training patches than their 95th-percentile nearest-neighbour
  distance; shortest vs least-cost route across the frame.

## Addendum M — own dataset from raw drone and front-camera images (registered 2026-10-12, BEFORE running)
- **Idea (user, 2026-10-12):** build a new dataset straight from the raw recordings (no 1.5 m patch dataset): whole
  drone images and whole front-camera images, labelled from the robot's own sensors along its track; compare drone vs
  front camera.
- **Track points:** every 0.35 m of wheel-odometry travel in s3 R1 and R2. Label window = time to travel 1.5 m centred
  on the point (paper α). Mz = ln(1 + 1–20 Hz band power of imu_0/data_raw a_z), Mω = mean roll/pitch-rate norm
  (`ml/terrain_costs/labels.py`, no smoothing). Kept only if STEADY in the window (speed > 0.2 m/s, speed CV < 0.10,
  |acceleration| < 0.5 m/s², |yaw rate| < 10 °/s, joystick range < 0.05 m/s). Surface = terrain of the nearest
  eye-verified dataset-v5 patch of the same recording within 0.6 m, else excluded.
- **Drone feature:** DINOv2 ViT-S/14 on the whole drone frame resampled north-up at 1.25 cm/px (±10 m, robot blanked
  within 1 m); a point's feature = mean token in its 1.5 m square (heading-aligned), over frames where the point is
  1.9–4.0 m from the robot.
- **Front feature:** DINOv2 on the whole D435 colour image (672 × 504, every 3rd frame); the 1.5 m ground square is
  projected with `front_camera_model` (depth-derived mount, IMU roll/pitch, odometry pose) and the tokens it covers are
  averaged; frames where the point is 2–5 m ahead (NEAR, as Table I) and, separately, 5–10 m ahead (FAR).
- **Head (primary, the paper protocol):** 384-256-64-1 sigmoid, min-max labels, Adam 5e-5, batch 256, 100 epochs, best
  of 10 % validation, 3 seeds. Baselines: constant; surface type (training mean per surface).
- **Tests:** J1 = 5 folds of 40 m along-track blocks (s3 R1 + R2); J3 = train R1 → test R2 (other field). Mz primary,
  Mω secondary. Cluster bootstrap over 10 m along-track stretches (5000). PASS = 95 % CI of the difference < 0.
- **Decisions fixed now:**
  - M1 drone vs surface type (J1 and J3): PASS = the drone image sees more than the surface type.
  - M2 drone vs front NEAR on paired points (J1): PASS = paper Table I effect at 2–5 m.
  - M3 drone vs front FAR on paired points (J1): PASS = drone better than looking 5–10 m ahead.
  - A leak control is reported with every J1 result: test points > 10 m from every training point.

## Addendum N — the same whole-image tests with DINOv3 and ResNet18 (registered 2026-10-12, BEFORE running)
- **Why (user):** compare ResNet18, DINOv2 and DINOv3 in every test, not only on patches.
- **Backbones, all FROZEN, same head (paper protocol, 3 seeds), same data, folds, baselines and statistics as the
  original test:** DINOv2 ViT-S/14 (tokens 14 px, done); DINOv3 ViT-S/16 (tokens 16 px; grids made multiples of 16:
  1600 px drone grid, 672 × 512 front image); ResNet18 ImageNet-1k (`models/pretrained/resnet18_imagenet1k_v1.pth`),
  features = layer3 output (256 channels, stride 16) used as tokens. ResNet18 here is NOT the paper's fine-tuned
  ResNet18 (that one is in the patch tests); this is labelled in every table.
- **Tests repeated:** Addendum L (whole drone frame vs crop, post-hoc paper head, J1 and J2), Addendum M (raw-image
  dataset: drone, front 2–5 m and 5–10 m, sky control; J1 and J3 = new field; Mz and Mω), Addendum K (appearance
  clusters within a surface, adds ResNet18). Patch-level tests and the paired drone/front Table I already include all three.
- **Decision fixed now:** the backbone comparison is reported per test with 95 % CIs of the RMSE differences
  (cluster bootstrap, 10 m stretches); "best" only where a CI excludes 0.

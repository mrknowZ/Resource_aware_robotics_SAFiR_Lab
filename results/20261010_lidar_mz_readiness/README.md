# Real LiDAR → Mz readiness audit — 2026-10-10 EDT

**Domain:** real Jackal j100_0751. **Repository state:** `main`/`7f69231` plus unrelated uncommitted camera work. **Result:** PARTIAL DATA, NO EVALUATED LiDAR→Mz MODEL. This is an inventory, not a trained baseline or validation result. No ROS process or robot was started.

## Available signals

- Session 1 asphalt: `datasets/field/20260926_jackal_outdoor_s1/clean_v1/media/lidar_index.csv` has **1,207 indexed clouds**, with `lidar_npz/` containing `xyz`, intensity and frame ID. `results/20261004_jackal_s1_s2_labels/s1_asphalt_patch_1p5m.csv` has timestamped real Mz.
- Session 2 grass: `datasets/field/20261004_jackal_outdoor_s2/lidar/lidar_index.csv` has **2,104 indexed clouds**, same point schema; `results/20261004_jackal_s1_s2_labels/s2_grass_patch_1p5m.csv` has timestamped real Mz. The scans were converted from VLP-16 packets using the recorded VLP16 calibration.
- Session 3 has VLP-16 packets in the recorded bags (`experiments/20261007_jackal_outdoor_s3/SESSION_NOTES.md`). No session-3 converted `lidar_index.csv` was located under `datasets/field/20261007_jackal_outdoor_s3/` during this audit. The existing converter temporarily records another points bag and leaves it under `/tmp`. With only about 23 GB free at the final `df -h .` check, a full 9 GB session-3 replay/conversion could exhaust storage; it was **not** started. A bounded-window conversion with a preflight space estimate and preserved originals is the next safe software step.
- `scripts/field/build_trajectory_labels.py` uses per-scan ground percentiles for `d_min_m` and new observed cells; these are outcome labels. It does **not** compute a patch-aligned ground-height, plane-residual or roughness input vector and does not train LiDAR→Mz.

## LiDAR transform found in the saved TF/URDF

Session-2 `tables/tf.csv.gz` and `robot_description.txt` contain `base_link → lidar3d_0_link` at zero translation/rotation and `lidar3d_0_link → lidar3d_0_laser` at `(0,0,0.0377)` m with identity rotation. Sample NPZ files from both S1 and S2 declare `frame_id=lidar3d_0_laser`; the odometry table has planar x/y/yaw. Thus a **nominal static LiDAR-to-base transform is available** and can be used for a first offline association. It has not been physically calibrated, and tilt/motion compensation require separate checks. This finding changes the earlier statement that an extrinsic was unavailable; the remaining gate is **verified patch association and geometry quality**, not discovery of the nominal transform.

## Why a predictor is not yet scientifically ready

The available clouds are in the LiDAR sensor frame. A pre-traversal ground patch must be mapped from the robot's reference trajectory into that sensor frame at a scan **before** the robot crosses it, using the nominal transform and odometry. The current percentile/obstacle heuristic does not establish that a selected point set corresponds to the future 1.5 m label location. Fitting a model to scans collected while traversing the patch could leak the outcome or turn this into local-contact perception instead of a pre-drive terrain predictor. Session 1 asphalt versus session 2 grass also confounds site/day with surface, so a two-session score would not establish generalization.

## Next reproducible software steps

1. Verify the saved nominal LiDAR→robot extrinsic against physical mounting or a stationary geometry check and quantify its uncertainty; resolve the `imu_0_link` double-parent issue separately. Record a transform hash. Do not tune a mount to make an Mz result pass.
2. Convert session-3 VLP-16 packets offline, after checking available disk space, into `datasets/field/20261007_jackal_outdoor_s3/lidar/` with source-bag hashes, time stamps and counts. Preserve original packets and any failed conversion log.
3. For each labelled patch, choose only scans available before traversal; transform patch corners to the scan frame. Compute mean ground height, height SD/range, local slope, plane residual, roughness, step/obstacle height, density, validity ratio and clearance. Record point count, spatial coverage, scan lead time and whether a plane fit was geometrically identifiable. Never replace missing geometry with zeros without a validity mask.
4. Validate alignment by drawing at least several labelled patch footprints on registered point clouds across each surface and checking temporal order. Freeze exclusion thresholds before reading Mz errors.
5. Evaluate constant and train-only-normalized ridge on identical run/site/block folds; report RMSE, MAE, label variance, group-bootstrap CIs, per-site failures and a held-out independent site where available. Store outputs in `results/<date>_lidar_mz/` with `README.md`, `config.json`, `split.csv`, `predictions.csv`, `metrics.json`, `bootstrap.json`, `plots/`, `logs/`, `failures.md`.

## Offline feature extraction completed after the inventory

`scripts/field/build_lidar_patch_features.py` now chooses the closest saved scan to **3.0 s before patch traversal**, requiring a ≤0.4 s timing error and refusing scans at/after traversal. It uses the saved nominal LiDAR→base transform and planar odometry to place the future 1.5 m patch into the scan's sensor frame. The fixed, label-independent feature set is ground-height mean/SD/range, along/cross slope, plane residual, roughness, step/obstacle height, point density, occupied-cell validity ratio and local clearance. It records invalid rows with reasons and never zero-fills missing geometry. It is **an exploratory input builder**, not a terrain predictor or proof of calibration.

Outputs in this folder:

- `s1_features_EXPLORATORY.csv`: 1,427 patch rows, 1,423 with enough points; 4 lacked a pre-traversal scan. Median 463 points/patch, occupied-cell ratio 0.472, plane residual 0.002 m. Surface: asphalt. Source SHA/domain still need to be frozen for a later experiment.
- `s2_features_EXPLORATORY.csv`: 1,241 patch rows, all passed the point-count rule. Median 373 points/patch, occupied-cell ratio 0.833, plane residual 0.010 m. Surface: grass.
- `alignment_examples.png` from `plot_alignment_examples.py`: four future patch footprints (S1 P1/P2, S2 P1/P2) fall ahead of the robot inside the saved scans. This is a **four-example visual check**, not a full registration or physical extrinsic validation. The difference in sparse asphalt rings and dense grass returns is visible; point density itself may reflect vegetation/site rather than fine terrain roughness.
- `s2_first5_features_DIAGNOSTIC.csv`: initial five-patch smoke output, retained for provenance.

The feature code was checked on an explicitly synthetic plane/obstacle fixture, and the selected label/battery/feature tests gave **44 passed** with pytest plugin autoload disabled. The system Python matplotlib is incompatible with its NumPy 2 build; plotting succeeded using the repository's `.venv-terrain/bin/python`. No environment package was changed. No model was trained, and these S1/S2 features cannot close the independent-site M3 gate because surface and session are confounded. A future held-out M3 evaluation should use session-3 and independent sites only after visual alignment and quality rules are frozen.

**Gate status:** IMPLEMENTED INPUT FEATURES, **NOT TESTED** as a predictor. M4 RGB+LiDAR fusion must wait for a validated aligned LiDAR feature table and geometry-only baseline.

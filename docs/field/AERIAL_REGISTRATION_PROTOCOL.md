# Real UAV ↔ Jackal registration gate

Prepared 2026-10-10 EDT; source state `main`/`7f69231`. Evidence: `docs/knowledge_base/data_pipeline.md` (session-3 local patch and GNSS analysis), `results/20261009_s3_verification/VERIFICATION.md`, and `results/20261010_s3_deployment/DEPLOYMENT_PACKAGE.md`. This is a preparation protocol, **not** a registered global map or a field-navigation authorization.

## Current measured limit

Local odometry/video registration supports patch extraction near the detected robot. It does not establish global position: odometry→robot GNSS residuals were about 11.6 m on R2 and 26 m on R1; against drone GNSS they were about 5.7 m and 22 m. Robot and drone standalone GNSS disagree by roughly 5.6 m and 13 m. The odometry similarity fit for R2 preferred a reflection, unexplained. Thus WGS84 route files in `results/20261010_s3_deployment/` must not be used as autonomous commands in an approximately 8 m corridor.

## Frames and immutable inputs

Name each frame explicitly: UAV image pixels `I`, local odometry `O` (per bag, resets at robot reboot), surveyed site frame `S`, and Earth coordinates `W` only if independently surveyed. Preserve original MP4, DJI telemetry, robot bags and SHA-256 manifests. Record video/robot clock transform, camera intrinsics, gimbal pitch, frame timestamps, robot detection quality and every transform with units, direction, covariance/residual and source. Do not equate DJI file creation time with robot time; session 3 needed a roughly 399 s correction. Do not use the same robot detections both to fit and independently score a transform without a held-out subset.

## Offline gate, before any new field work

1. For R1/R2, reproduce the existing robot-in-frame local check and plot residual versus time, view obliqueness, image distance from robot, route segment and camera height. Report median/p90/p99 as well as outliers, not only a pooled mean.
2. Fit a global `O→W` transform using each available source separately (robot GNSS, drone GNSS); report translation/rotation/scale/reflection and residuals on whole held-out path segments. Reject reflected or physically inconsistent solutions. A low fitting residual on the same points is not validation.
3. Evaluate any odometry-frame mosaic only within the accepted local radius from the tracked robot. Mark unseen/blurred/unregistered cells `invalid`, not low cost or safe. Propagate positional uncertainty to every raster cell; record map frame, resolution, origin, time, model SHA and calibration SHA.
4. If global residual remains metre-scale, keep outputs in the recording's local odometry frame for **offline analysis only**. Stop before geographic waypoints or autonomous route execution.

## Human-measured registration options

Choose and preregister one before collecting new data: (a) surveyed ground control points or clearly visible AprilTag/marker corners with coordinates in a site frame; (b) RTK on robot and UAV with checked base/corrections; or (c) an independently surveyed map plus visual localization. The operator measures marker coordinates and uncertainty, records the survey instrument and datum, and places markers so they span the planned map, not a single cluster. A subset is fitted; at least three non-collinear markers and separate held-out markers/landmarks assess error. Record start/end sync events and a stationary robot pose with known orientation. No AI agent moves the robot or flies the UAV.

## Acceptance and outputs

Freeze a maximum spatial-error requirement **from route clearance and map resolution before fitting**. For an 8 m corridor, the current 6–26 m disagreement plainly fails; do not choose a threshold afterward to pass. Score held-out marker/trajectory residuals, pixel reprojection, time-sync uncertainty, and worst-tail error. Also check that no accepted raster cell maps across an obstacle boundary under its uncertainty. If requirements fail, remain in local offline mode.

Future evaluation destination: `results/<date>_aerial_registration/` containing `README.md`, original-input hashes, transform/config JSON, fit and held-out point CSV, residual plots, uncertainty raster, failure cases and explicit PASS/FAIL/INCONCLUSIVE decision. Captures go to `experiments/`; any derived dataset to `datasets/`. Registration PASS is prerequisite to a real global aerial prior or Nav2 route.
